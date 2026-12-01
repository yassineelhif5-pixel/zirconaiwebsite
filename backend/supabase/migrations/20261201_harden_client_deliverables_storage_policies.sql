drop policy if exists client_deliverables_read_by_org on storage.objects;
create policy client_deliverables_read_by_org on storage.objects for select to authenticated using (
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
create policy client_deliverables_upload_by_org on storage.objects for insert to authenticated with check (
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
