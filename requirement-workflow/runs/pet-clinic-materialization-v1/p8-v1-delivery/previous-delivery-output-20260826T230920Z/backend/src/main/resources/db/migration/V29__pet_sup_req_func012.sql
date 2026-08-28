create table if not exists pet_sup_req_func012 (
  id bigint auto_increment primary key,
  name varchar(255) not null,
  notes text,
  created_at timestamp not null default current_timestamp,
  updated_at timestamp not null default current_timestamp on update current_timestamp
);
