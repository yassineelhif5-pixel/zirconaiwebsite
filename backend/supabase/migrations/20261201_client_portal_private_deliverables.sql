-- Private per-tenant file storage for client deliverables.
insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types)
values ('client-deliverables','client-deliverables',false,20971520,
 array[
  'application/pdf',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  'application/msword','application/vnd.ms-excel',
  'text/plain','text/csv','image/png','image/jpeg'
 ])
on conflict (id) do update set
 public=false,
 file_size_limit=excluded.file_size_limit,
 allowed_mime_types=excluded.allowed_mime_types;

drop policy if exists client_deliverables_read_by_org on storage.objects;
create policy client_deliverables_read_by_org on storage.objects
 for select to authenticated using (
  bucket_id='client-deliverables'
  and array_length(storage.foldername(name),1)=2
  and exists (
   select 1 from public.projects p
   join public.organizations o on o.id=p.organization_id and o.status='active'
   join public.organization_memberships m on m.organization_id=p.organization_id
   where p.id::text=split_part(storage.objects.name,'/',2)
     and p.organization_id::text=split_part(storage.objects.name,'/',1)
     and m.user_id=(select auth.uid())
  )
 );

drop policy if exists client_deliverables_upload_by_org on storage.objects;
create policy client_deliverables_upload_by_org on storage.objects
 for insert to authenticated with check (
  bucket_id='client-deliverables'
  and array_length(storage.foldername(name),1)=2
  and exists (
   select 1 from public.projects p
   join public.organization_memberships m on m.organization_id=p.organization_id
   where p.id::text=split_part(storage.objects.name,'/',2)
     and p.organization_id::text=split_part(storage.objects.name,'/',1)
     and m.user_id=(select auth.uid())
  )
 );
