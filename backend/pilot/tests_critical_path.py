from datetime import date
from django.test import SimpleTestCase
from django.urls import resolve
from pilot.critical_path import calculate_critical_path, CriticalPathError


class CriticalPathCalculationTests(SimpleTestCase):
    def setUp(self):
        self.tasks=[
            {"id":"a","title":"A","planned_start_at":date(2026,12,1),"planned_end_at":date(2026,12,2)},
            {"id":"b","title":"B","planned_start_at":None,"planned_end_at":None,"estimated_hours":16},
            {"id":"c","title":"C","planned_start_at":None,"planned_end_at":None,"estimated_hours":8},
            {"id":"d","title":"D","planned_start_at":None,"planned_end_at":None,"estimated_hours":8},
        ]
    def test_forward_and_backward_pass_identifies_critical_path(self):
        deps=[
            {"predecessor_task_id":"a","successor_task_id":"b","dependency_type":"FS","lag_days":0},
            {"predecessor_task_id":"b","successor_task_id":"d","dependency_type":"FS","lag_days":0},
            {"predecessor_task_id":"a","successor_task_id":"c","dependency_type":"FS","lag_days":0},
        ]
        result=calculate_critical_path(self.tasks,deps,base_date=date(2026,12,1))
        self.assertEqual(result["project_finish"],"2026-12-07")
        self.assertEqual(result["critical_task_ids"],["a","b","d"])
        self.assertEqual(next(x for x in result["tasks"] if x["id"]=="c")["total_float_days"],2)
    def test_all_dependency_types_are_supported(self):
        for kind in ("FS","SS","FF","SF"):
            result=calculate_critical_path(self.tasks,[{"predecessor_task_id":"a","successor_task_id":"b","dependency_type":kind,"lag_days":1}],base_date=date(2026,12,1))
            self.assertTrue(result["project_finish"])
    def test_weekend_and_holiday_are_skipped(self):
        tasks=[{"id":"a","title":"A","planned_start_at":date(2026,12,4),"planned_end_at":date(2026,12,4)}, {"id":"b","title":"B","planned_start_at":None,"planned_end_at":None,"estimated_hours":8}]
        deps=[{"predecessor_task_id":"a","successor_task_id":"b","dependency_type":"FS","lag_days":0}]
        result=calculate_critical_path(tasks,deps,workdays={1,2,3,4,5},holidays={date(2026,12,7)})
        self.assertEqual(result["tasks"][1]["early_start"],"2026-12-08")

    def test_dependency_cycle_is_rejected(self):
        deps=[{"predecessor_task_id":"a","successor_task_id":"b","dependency_type":"FS","lag_days":0},{"predecessor_task_id":"b","successor_task_id":"a","dependency_type":"FS","lag_days":0}]
        with self.assertRaises(CriticalPathError):calculate_critical_path(self.tasks,deps)
    def test_dependency_outside_project_is_rejected(self):
        with self.assertRaises(CriticalPathError):
            calculate_critical_path(self.tasks,[{"predecessor_task_id":"missing","successor_task_id":"b","dependency_type":"FS","lag_days":0}])
    def test_critical_path_route_is_registered(self):
        import uuid
        self.assertEqual(resolve(f"/api/pilot/projects/{uuid.uuid4()}/critical-path/").url_name,"pilot-project-critical-path")
