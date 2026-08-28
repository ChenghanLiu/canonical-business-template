create table if not exists customer_requirements_reservation_detail (
  id bigint auto_increment primary key,
  reservation_id bigint not null,
  typed_customer_domain_attributes varchar(255),
  created_at timestamp not null default current_timestamp,
  updated_at timestamp not null default current_timestamp on update current_timestamp,
  constraint fk_customer_requirements_reservation_detail_reservation foreign key (reservation_id) references reservation(id),
  constraint uq_customer_requirements_reservation_detail_parent unique (reservation_id)
);
