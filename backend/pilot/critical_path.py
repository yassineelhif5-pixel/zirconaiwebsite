from collections import defaultdict, deque
from datetime import timedelta
from django.db import connection
from django.utils import timezone


class CriticalPathError(Exception):
    pass


def calculate_critical_path(tasks, dependencies, base_date=None):
    if not tasks:
        return {"project_finish":None,"critical_task_ids":[],"tasks":[]}
    base_date=base_date or timezone.localdate()
    nodes={}
    for task in tasks:
        tid=str(task["id"])
        start=task.get("planned_start_at")
        end=task.get("planned_end_at")
        if isinstance(start,str):start=timezone.datetime.fromisoformat(start).date()
        if isinstance(end,str):end=timezone.datetime.fromisoformat(end).date()
        estimate=task.get("estimated_hours")
        if start and end:duration=max(1,(end-start).days+1)
        elif estimate is not None:duration=max(1,int((float(estimate)+7.999)//8))
        else:duration=1
        floor=start or (end-timedelta(days=duration-1) if end else base_date)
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
            candidate=earliest[pred]+timedelta(days=offset)
            if candidate>start:start=candidate
        earliest[tid]=start
    finishes={tid:earliest[tid]+timedelta(days=nodes[tid]["duration_days"]) for tid in nodes}
    project_finish=max(finishes.values())
    latest={}
    for tid in reversed(order):
        if not outgoing[tid]:
            latest[tid]=project_finish-timedelta(days=nodes[tid]["duration_days"])
        else:
            latest[tid]=min(latest[succ]-timedelta(days=offset) for succ,offset in outgoing[tid])
    results=[]
    for tid in order:
        slack=(latest[tid]-earliest[tid]).days
        results.append({
            "id":tid,"title":nodes[tid]["title"],"duration_days":nodes[tid]["duration_days"],
            "early_start":earliest[tid].isoformat(),"early_finish":finishes[tid].isoformat(),
            "late_start":latest[tid].isoformat(),
            "total_float_days":slack,"critical":slack==0
        })
    return {"project_finish":project_finish.isoformat(),
            "critical_task_ids":[item["id"] for item in results if item["critical"]],
            "tasks":results}


def project_critical_path(project_id):
    from uuid import UUID
    try:pid=str(UUID(str(project_id)))
    except (ValueError,TypeError,AttributeError) as exc:raise CriticalPathError("Invalid project ID.") from exc
    with connection.cursor() as cur:
        cur.execute("SELECT id FROM public.projects WHERE id=%s",[pid])
        if not cur.fetchone():raise CriticalPathError("Project not found.")
        cur.execute("""SELECT id,title,planned_start_at,planned_end_at,estimated_hours
                       FROM public.project_tasks WHERE project_id=%s ORDER BY created_at,id""",[pid])
        tasks=[dict(zip(("id","title","planned_start_at","planned_end_at","estimated_hours"),r)) for r in cur.fetchall()]
        cur.execute("""SELECT predecessor_task_id,successor_task_id,dependency_type,lag_days
                       FROM public.project_task_dependencies WHERE project_id=%s""",[pid])
        deps=[dict(zip(("predecessor_task_id","successor_task_id","dependency_type","lag_days"),r)) for r in cur.fetchall()]
    result=calculate_critical_path(tasks,deps)
    result["project_id"]=pid
    return result
