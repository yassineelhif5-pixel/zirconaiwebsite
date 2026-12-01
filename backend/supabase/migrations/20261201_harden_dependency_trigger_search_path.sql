-- Harden the dependency trigger against mutable search_path resolution.
ALTER FUNCTION public.prevent_project_task_dependency_cycles()
  SET search_path = pg_catalog, public, pg_temp;
