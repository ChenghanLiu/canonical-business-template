create table if not exists reservation (
  id bigint auto_increment primary key,
  demo_key varchar(255) not null,
  created_at timestamp not null default current_timestamp,
  updated_at timestamp not null default current_timestamp on update current_timestamp
);
