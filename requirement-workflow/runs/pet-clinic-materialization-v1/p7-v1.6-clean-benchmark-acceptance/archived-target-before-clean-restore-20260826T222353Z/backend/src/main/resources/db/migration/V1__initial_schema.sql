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

create table resources (
  id bigint primary key auto_increment,
  name varchar(255) not null,
  category varchar(255) not null,
  description text,
  image_url varchar(255),
  status enum('ACTIVE','INACTIVE','MAINTENANCE') not null,
  total_quantity integer not null,
  available_quantity integer not null,
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  index idx_resource_name (name)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table bookings (
  id bigint primary key auto_increment,
  user_id bigint not null,
  resource_id bigint not null,
  start_time datetime(6) not null,
  end_time datetime(6) not null,
  status enum('PENDING','APPROVED','REJECTED','CANCELLED','COMPLETED') not null,
  amount decimal(38,2),
  notes varchar(255),
  decision_note varchar(255),
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  constraint fk_booking_user foreign key (user_id) references users(id),
  constraint fk_booking_resource foreign key (resource_id) references resources(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table orders (
  id bigint primary key auto_increment,
  order_number varchar(255) not null unique,
  user_id bigint not null,
  total_amount decimal(38,2) not null,
  payment_status enum('UNPAID','PAID','REFUNDED') not null,
  business_status enum('CREATED','PROCESSING','COMPLETED','CANCELLED') not null,
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  constraint fk_order_user foreign key (user_id) references users(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table order_items (
  id bigint primary key auto_increment,
  order_id bigint not null,
  resource_id bigint,
  item_name varchar(255) not null,
  quantity integer not null,
  unit_price decimal(38,2) not null,
  constraint fk_order_item_order foreign key (order_id) references orders(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table rentals (
  id bigint primary key auto_increment,
  user_id bigint not null,
  resource_id bigint not null,
  rental_start datetime(6) not null,
  expected_end datetime(6) not null,
  actual_return_time datetime(6),
  rental_price decimal(38,2),
  deposit decimal(38,2),
  deposit_refund_amount decimal(38,2),
  refund_note varchar(255),
  status enum('CREATED','PAID','ACTIVE','RETURNED','OVERDUE','COMPLETED','CANCELLED') not null,
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  constraint fk_rental_user foreign key (user_id) references users(id),
  constraint fk_rental_resource foreign key (resource_id) references resources(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table wallets (
  id bigint primary key auto_increment,
  user_id bigint not null unique,
  balance decimal(38,2) not null,
  constraint fk_wallet_user foreign key (user_id) references users(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table wallet_transactions (
  id bigint primary key auto_increment,
  wallet_id bigint not null,
  type enum('RECHARGE','DEBIT','REFUND','DEPOSIT_REFUND') not null,
  amount decimal(38,2) not null,
  note varchar(255),
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  constraint fk_wallet_tx_wallet foreign key (wallet_id) references wallets(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table forum_posts (
  id bigint primary key auto_increment,
  author_id bigint not null,
  title varchar(255) not null,
  content text not null,
  image_url varchar(255),
  deleted bit not null,
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  constraint fk_post_author foreign key (author_id) references users(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table forum_comments (
  id bigint primary key auto_increment,
  post_id bigint not null,
  author_id bigint not null,
  parent_id bigint,
  content text not null,
  deleted bit not null,
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  constraint fk_comment_post foreign key (post_id) references forum_posts(id),
  constraint fk_comment_author foreign key (author_id) references users(id),
  constraint fk_comment_parent foreign key (parent_id) references forum_comments(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table forum_likes (
  id bigint primary key auto_increment,
  post_id bigint not null,
  user_id bigint not null,
  unique key uk_forum_like (post_id, user_id),
  constraint fk_like_post foreign key (post_id) references forum_posts(id),
  constraint fk_like_user foreign key (user_id) references users(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table feedback (
  id bigint primary key auto_increment,
  user_id bigint not null,
  subject varchar(255) not null,
  message text not null,
  image_url varchar(255),
  status enum('OPEN','PROCESSING','RESOLVED') not null,
  reply text,
  created_at datetime(6) not null,
  updated_at datetime(6) not null,
  constraint fk_feedback_user foreign key (user_id) references users(id)
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table announcements (
  id bigint primary key auto_increment,
  title varchar(255) not null,
  content text not null,
  published bit not null,
  created_at datetime(6) not null,
  updated_at datetime(6) not null
) character set utf8mb4 collate utf8mb4_unicode_ci;

create table banners (
  id bigint primary key auto_increment,
  title varchar(255) not null,
  image_url varchar(255) not null,
  link_url varchar(255),
  sort_order integer not null,
  enabled bit not null,
  created_at datetime(6) not null,
  updated_at datetime(6) not null
) character set utf8mb4 collate utf8mb4_unicode_ci;
