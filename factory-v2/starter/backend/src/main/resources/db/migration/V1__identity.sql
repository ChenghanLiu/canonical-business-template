create table permissions (
  id bigint primary key auto_increment,
  code varchar(120) not null unique,
  description varchar(255) not null
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table roles (
  id bigint primary key auto_increment,
  code varchar(80) not null unique,
  name varchar(120) not null,
  description varchar(255)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table role_permissions (
  role_id bigint not null,
  permission_id bigint not null,
  primary key (role_id, permission_id),
  constraint fk_role_permissions_role foreign key (role_id) references roles(id),
  constraint fk_role_permissions_permission foreign key (permission_id) references permissions(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table users (
  id bigint primary key auto_increment,
  username varchar(80) not null unique,
  email varchar(160) not null unique,
  password_hash varchar(255) not null,
  display_name varchar(255) not null,
  enabled bit not null,
  phone varchar(255),
  created_at datetime(6) not null,
  updated_at datetime(6) not null
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table user_roles (
  user_id bigint not null,
  role_id bigint not null,
  primary key (user_id, role_id),
  constraint fk_user_roles_user foreign key (user_id) references users(id),
  constraint fk_user_roles_role foreign key (role_id) references roles(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

