create table media_assets (
  id bigint primary key auto_increment,
  file_name varchar(255) not null,
  original_name varchar(255) not null,
  storage_path varchar(255) not null,
  public_url varchar(255) not null,
  mime_type varchar(120) not null,
  file_size bigint not null,
  alt_text varchar(255),
  caption varchar(255),
  sort_order integer not null,
  owner_type varchar(255),
  owner_id bigint,
  slot_name varchar(255),
  cover bit not null,
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  index idx_media_context (owner_type, owner_id, slot_name, sort_order),
  index idx_media_created (created_at)
) character set utf8mb4 collate utf8mb4_unicode_ci;

insert into permissions(code, description)
select 'MEDIA_MANAGE','Manage reusable media assets'
where not exists (select 1 from permissions where code='MEDIA_MANAGE');

insert into role_permissions(role_id, permission_id)
select r.id, p.id from roles r join permissions p on p.code='MEDIA_MANAGE'
where r.code in ('ADMIN','STAFF')
  and not exists (
    select 1 from role_permissions rp where rp.role_id = r.id and rp.permission_id = p.id
  );
