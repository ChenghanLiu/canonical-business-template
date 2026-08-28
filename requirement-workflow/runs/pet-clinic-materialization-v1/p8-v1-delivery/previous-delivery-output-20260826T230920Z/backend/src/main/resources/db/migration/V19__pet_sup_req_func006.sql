create table if not exists pet_sup_req_func006 (
  id bigint auto_increment primary key,
  owner_id bigint not null,
  name varchar(255) not null,
  notes text,
  created_at timestamp not null default current_timestamp,
  updated_at timestamp not null default current_timestamp on update current_timestamp
);
create index idx_pet_sup_req_func006_owner on pet_sup_req_func006(owner_id);
