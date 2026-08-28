create table categories (
  id bigint primary key auto_increment,
  name varchar(255) not null unique,
  description text,
  status enum('ACTIVE','INACTIVE') not null,
  sort_order integer not null,
  parent_category_id bigint,
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  constraint fk_category_parent foreign key (parent_category_id) references categories(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

alter table resources
  add column category_ref_id bigint null,
  add column summary varchar(255) null,
  add column display_price decimal(38,2) null,
  add column capacity integer null,
  add column stock integer null,
  add constraint fk_resource_category_ref foreign key (category_ref_id) references categories(id);

insert into categories(name, description, status, sort_order, created_at, updated_at)
select distinct category, concat('Reference category: ', category), 'ACTIVE', 0, now(6), now(6)
from resources
where category is not null and category <> ''
  and not exists (select 1 from categories c where c.name = resources.category);

update resources r join categories c on c.name = r.category
set r.category_ref_id = c.id,
    r.summary = coalesce(r.summary, left(r.description, 180)),
    r.stock = coalesce(r.stock, r.available_quantity);

alter table bookings modify status enum('PENDING','APPROVED','ACTIVE','REJECTED','CANCELLED','COMPLETED') not null;

create table reservation_status_history (
  id bigint primary key auto_increment,
  booking_id bigint not null,
  from_status enum('PENDING','APPROVED','ACTIVE','REJECTED','CANCELLED','COMPLETED') null,
  to_status enum('PENDING','APPROVED','ACTIVE','REJECTED','CANCELLED','COMPLETED') not null,
  changed_by_id bigint not null,
  changed_at datetime(6) not null,
  note varchar(255),
  index idx_reservation_history_booking (booking_id, changed_at),
  constraint fk_reservation_history_booking foreign key (booking_id) references bookings(id),
  constraint fk_reservation_history_user foreign key (changed_by_id) references users(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

alter table orders modify business_status enum('CREATED','PROCESSING','PAID','FULFILLED','COMPLETED','CANCELLED','REFUNDED') not null;
alter table feedback modify status enum('OPEN','PROCESSING','IN_PROGRESS','RESOLVED','CLOSED') not null;

create table tasks (
  id bigint primary key auto_increment,
  type varchar(80) not null,
  title varchar(255) not null,
  description text,
  assignee_id bigint,
  created_by_id bigint not null,
  related_entity_type varchar(255),
  related_entity_id bigint,
  priority enum('LOW','NORMAL','HIGH','URGENT') not null,
  status enum('PENDING','IN_PROGRESS','COMPLETED','CANCELLED','ISSUE_REPORTED') not null,
  scheduled_at datetime(6),
  due_at datetime(6),
  started_at datetime(6),
  completed_at datetime(6),
  note text,
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  index idx_task_status (status),
  index idx_task_assignee (assignee_id),
  constraint fk_task_assignee foreign key (assignee_id) references users(id),
  constraint fk_task_creator foreign key (created_by_id) references users(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table task_notes (
  id bigint primary key auto_increment,
  task_id bigint not null,
  author_id bigint not null,
  note text not null,
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  index idx_task_note_task (task_id, created_at),
  constraint fk_task_note_task foreign key (task_id) references tasks(id),
  constraint fk_task_note_author foreign key (author_id) references users(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table reviews (
  id bigint primary key auto_increment,
  owner_id bigint not null,
  target_type varchar(80) not null,
  target_id bigint not null,
  rating integer not null,
  text text not null,
  status enum('PENDING','VISIBLE','HIDDEN','REJECTED') not null,
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  index idx_review_target (target_type, target_id, status),
  constraint fk_review_owner foreign key (owner_id) references users(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table in_app_notifications (
  id bigint primary key auto_increment,
  user_id bigint not null,
  type varchar(80) not null,
  title varchar(255) not null,
  message text not null,
  read_flag bit not null,
  related_entity_type varchar(255),
  related_entity_id bigint,
  created_at datetime(6) not null,
  index idx_notification_user_read (user_id, read_flag, created_at),
  index idx_notification_related (related_entity_type, related_entity_id),
  constraint fk_notification_user foreign key (user_id) references users(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

insert into permissions(code, description)
select code, description from (
  select 'CATEGORY_READ' code, 'Read categories' description union all
  select 'CATEGORY_MANAGE', 'Manage categories' union all
  select 'TASK_CREATE', 'Create tasks' union all
  select 'TASK_ASSIGN', 'Assign tasks' union all
  select 'TASK_READ_ASSIGNED', 'Read assigned tasks' union all
  select 'TASK_READ_ALL', 'Read all tasks' union all
  select 'TASK_START_ASSIGNED', 'Start assigned tasks' union all
  select 'TASK_COMPLETE_ASSIGNED', 'Complete assigned tasks' union all
  select 'TASK_CANCEL', 'Cancel tasks' union all
  select 'TASK_MANAGE', 'Manage all tasks' union all
  select 'REVIEW_CREATE_OWN', 'Create own reviews' union all
  select 'REVIEW_MODERATE', 'Moderate reviews' union all
  select 'NOTIFICATION_READ_OWN', 'Read own notifications'
) p
where not exists (select 1 from permissions existing where existing.code = p.code);

insert ignore into role_permissions(role_id, permission_id)
select r.id, p.id from roles r join permissions p on p.code in
('CATEGORY_READ','CATEGORY_MANAGE','TASK_CREATE','TASK_ASSIGN','TASK_READ_ALL','TASK_CANCEL','TASK_MANAGE','REVIEW_MODERATE','MEDIA_MANAGE')
where r.code='ADMIN';

insert ignore into role_permissions(role_id, permission_id)
select r.id, p.id from roles r join permissions p on p.code in
('CATEGORY_READ','TASK_READ_ASSIGNED','TASK_START_ASSIGNED','TASK_COMPLETE_ASSIGNED','REVIEW_MODERATE','NOTIFICATION_READ_OWN')
where r.code='STAFF';

insert ignore into role_permissions(role_id, permission_id)
select r.id, p.id from roles r join permissions p on p.code in
('CATEGORY_READ','REVIEW_CREATE_OWN','NOTIFICATION_READ_OWN')
where r.code='USER';
