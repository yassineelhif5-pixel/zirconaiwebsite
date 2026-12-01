from collections import defaultdict, deque
from datetime import date, timedelta
import math
from django.db import connection
from django.utils import timezone


class CriticalPathError(Exception):
    pass


def _is_working_day(day, workdays, holidays):
    return day.isoweekday() in workdays and day not in holidays


def _roll_workday(day, direction, workdays, holidays):
    while not _is_working_day(day, workdays, holidays):
        day += timedelta(days=direction)
    return day


def _add_workdays(day, count, workdays, holidays):
    direction = 1 if count >= 0 else -1
    current = _roll_workday(day, direction, workdays, holidays)
    for _ in range(abs(count)):
        current += timedelta(days=direction)
        current = _roll_workday(current, direction, workdays, holidays)
    return current


def _workday_distance(start, end, workdays, holidays):
    if start == end:
        return 0
    direction = 1 if end > start else -1
    current = start
    total = 0
    while current != end:
        current += timedelta(days=direction)
        if _is_working_day(current, workdays, holidays):
            total += direction
    return total


def _duration_between(start, end, workdays, holidays):
    if end < start:
        raise CriticalPathError("A task planned end date precedes its start date.")
    current = start
    count = 0
    while current <= end:
        if _is_working_day(current, workdays, holidays):
            count += 1
        current += timedelta(days=1)
    return max(1, count)


def calculate_critical_path(tasks, dependencies, base_date=None, workdays=None, holidays=None):
    if not tasks:
        return {"project_finish":None,"critical_task_ids":[],"tasks":[]}
    base_date=base_date or timezone.localdate()
    workdays=set((1,2,3,4,5) if workdays is None else workdays)
    holidays=set(holidays or ())
    if not workdays or any(day not in range(1,8) for day in workdays):
        raise CriticalPathError("The business calendar must contain ISO weekdays 1 to 7.")
    nodes={}
    for task in tasks:
        tid=str(task["id"])
        start=task.get("planned_start_at")
        end=task.get("planned_end_at")
        if isinstance(start,str):start=date.fromisoformat(start)
        if isinstance(end,str):end=date.fromisoformat(end)
        estimate=task.get("estimated_hours")
        if start and end:duration=_duration_between(start,end,workdays,holidays)
        elif estimate is not None:duration=max(1,math.ceil(float(estimate)/8))
        else:duration=1
        floor=_roll_workday(start or (_add_workdays(end,-(duration-1),workdays,holidays) if end else base_date),1,workdays,holidays)
        nodes[tid]={"id":tid,"title":task["title"],"duration_days":duration,"planned_start":start,"planned_end":end,"base_start":floor}
    outgoing=defaultdict(list);incoming=defaultdict(list);indegree={tid:0 for tid in nodes}
    for dep in dependencies:
        pred=str(dep["predecessor_task_id"]);succ=str(dep["successor_task_id"])
        if pred not in nodes or succ not in nodes:raise CriticalPathError("A dependency references a task outside the project.")
        kind=dep["dependency_type"];lag=int(dep.get("lag_days") or 0)
        dp=nodes[pred]["duration_days"];ds=nodes[succ]["duration_days"]
        offset={"FS":dp+lag,"SS":lag,"FF":dp+lag-ds,"SF":lag-ds}.get(kind)
        if offset is None:raise CriticalPathError("Unsupported dependency type.")
        outgoing[pred].append((succ,offset));incoming[succ].append((pred,offset));indegree[succ]+=1
    queue=deque(sorted(tid for tid,n in indegree.items() if n==0));order=[]
    while queue:
        tid=queue.popleft();order.append(tid)
        for succ,_ in outgoing[tid]:
            indegree[succ]-=1
            if indegree[succ]==0:queue.append(succ)
    if len(order)!=len(nodes):raise CriticalPathError("Dependency cycle detected; cannot calculate critical path.")
    earliest={}
    for tid in order:
        start=nodes[tid]["base_start"]
        for pred,offset in incoming[tid]:
            candidate=_add_workdays(earliest[pred],offset,workdays,holidays)
            if candidate>start:start=candidate
        earliest[tid]=start
    finishes={tid:_add_workdays(earliest[tid],nodes[tid]["duration_days"],workdays,holidays) for tid in nodes}
    project_finish_exclusive=max(finishes.values())
    project_finish=_add_workdays(project_finish_exclusive,-1,workdays,holidays)
    latest={}
    for tid in reversed(order):
        if not outgoing[tid]:
            latest[tid]=_add_workdays(project_finish_exclusive,-nodes[tid]["duration_days"],workdays,holidays)
        else:
            latest[tid]=min(_add_workdays(latest[succ],-offset,workdays,holidays) for succ,offset in outgoing[tid])
    results=[]
    for tid in order:
        slack=_workday_distance(earliest[tid],latest[tid],workdays,holidays)
        results.append({
            "id":tid,"title":nodes[tid]["title"],"duration_days":nodes[tid]["duration_days"],
            "early_start":earliest[tid].isoformat(),"early_finish":_add_workdays(earliest[tid],nodes[tid]["duration_days"]-1,workdays,holidays).isoformat(),
            "late_start":latest[tid].isoformat(),
            "total_float_days":slack,"critical":slack<=0
        })
    return {"project_finish":project_finish.isoformat(),
            "critical_task_ids":[item["id"] for item in results if item["critical"]],
            "tasks":results}


def project_critical_path(project_id):
    from uuid import UUID
    try:pid=str(UUID(str(project_id)))
    except (ValueError,TypeError,AttributeError) as exc:raise CriticalPathError("Invalid project ID.") from exc
    with connection.cursor() as cur:
        cur.execute("SELECT organization_id FROM public.projects WHERE id=%s",[pid])
        project=cur.fetchone()
        if not project:raise CriticalPathError("Project not found.")
        org_id=project[0]
        cur.execute("SELECT workdays FROM public.organization_work_calendars WHERE organization_id=%s",[org_id])
        calendar=cur.fetchone()
        workdays=calendar[0] if calendar else [1,2,3,4,5]
        cur.execute("SELECT holiday_date FROM public.organization_calendar_holidays WHERE organization_id=%s",[org_id])
        holidays={row[0] for row in cur.fetchall()}
        cur.execute("""SELECT id,title,planned_start_at,planned_end_at,estimated_hours
                       FROM public.project_tasks WHERE project_id=%s ORDER BY created_at,id""",[pid])
        tasks=[dict(zip(("id","title","planned_start_at","planned_end_at","estimated_hours"),r)) for r in cur.fetchall()]
        cur.execute("""SELECT predecessor_task_id,successor_task_id,dependency_type,lag_days
                       FROM public.project_task_dependencies WHERE project_id=%s""",[pid])
        deps=[dict(zip(("predecessor_task_id","successor_task_id","dependency_type","lag_days"),r)) for r in cur.fetchall()]
    result=calculate_critical_path(tasks,deps,workdays=workdays,holidays=holidays)
    result["project_id"]=pid
    return result
