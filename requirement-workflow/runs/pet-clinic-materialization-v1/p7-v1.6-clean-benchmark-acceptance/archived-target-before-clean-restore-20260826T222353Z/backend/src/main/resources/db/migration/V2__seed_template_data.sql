insert into permissions(code, description) values
('USER_READ','Read user accounts'),('USER_MANAGE','Manage users and role assignments'),
('RESOURCE_READ','Read resources'),('RESOURCE_MANAGE','Manage resources'),
('BOOKING_CREATE','Create bookings'),('BOOKING_READ_OWN','Read own bookings'),('BOOKING_READ_ALL','Read all bookings'),('BOOKING_APPROVE','Approve or reject bookings'),
('ORDER_CREATE','Create demo orders'),('ORDER_MANAGE','Manage orders'),
('RENTAL_CREATE','Create rentals'),('RENTAL_MANAGE','Manage rental lifecycle'),
('WALLET_USE','Use wallet balance and ledger'),('FORUM_POST','Post and comment in forum'),('FORUM_MODERATE','Moderate forum content'),
('FEEDBACK_CREATE','Submit feedback'),('FEEDBACK_MANAGE','Reply to feedback'),
('ANNOUNCEMENT_MANAGE','Manage announcements'),('BANNER_MANAGE','Manage banners'),('DASHBOARD_READ','Read dashboard statistics');

insert into roles(code, name, description) values
('ADMIN','Administrator','Full template administrator'),
('STAFF','Staff','Operational staff preset'),
('USER','User','Customer/end-user preset');

insert into role_permissions(role_id, permission_id)
select r.id, p.id from roles r join permissions p on p.code in
('USER_READ','USER_MANAGE','RESOURCE_READ','RESOURCE_MANAGE','BOOKING_READ_ALL','BOOKING_APPROVE','ORDER_MANAGE','RENTAL_MANAGE','FORUM_MODERATE','FEEDBACK_MANAGE','ANNOUNCEMENT_MANAGE','BANNER_MANAGE','DASHBOARD_READ')
where r.code='ADMIN';

insert into role_permissions(role_id, permission_id)
select r.id, p.id from roles r join permissions p on p.code in
('USER_READ','RESOURCE_READ','RESOURCE_MANAGE','BOOKING_READ_ALL','BOOKING_APPROVE','ORDER_MANAGE','RENTAL_MANAGE','FORUM_MODERATE','FEEDBACK_MANAGE','ANNOUNCEMENT_MANAGE','BANNER_MANAGE','DASHBOARD_READ')
where r.code='STAFF';

insert into role_permissions(role_id, permission_id)
select r.id, p.id from roles r join permissions p on p.code in
('RESOURCE_READ','BOOKING_CREATE','BOOKING_READ_OWN','ORDER_CREATE','RENTAL_CREATE','WALLET_USE','FORUM_POST','FEEDBACK_CREATE')
where r.code='USER';

insert into users(username,email,password_hash,display_name,enabled,created_at,updated_at) values
('admin','admin@example.local','$2a$10$Bog.jlvGVERSlbLbITijRejwN4D/9ByqHlOnBCDApUTQQve.WQmhO','Template Admin',1,now(6),now(6)),
('staff','staff@example.local','$2a$10$8HCGZ.c4T1fzO60y39ZZ8.MMDxEn0ALw6HOTb2LsZJlXQAlrkql/e','Demo Staff',1,now(6),now(6)),
('user','user@example.local','$2a$10$Mw9YBif5iUAubAZXyJkT/OKOpOL/TWbIVh8HS55gtbYAHuD6dkITS','Demo User',1,now(6),now(6));

insert into user_roles(user_id, role_id) select u.id, r.id from users u join roles r on r.code='ADMIN' where u.username='admin';
insert into user_roles(user_id, role_id) select u.id, r.id from users u join roles r on r.code='STAFF' where u.username='staff';
insert into user_roles(user_id, role_id) select u.id, r.id from users u join roles r on r.code='USER' where u.username='user';

insert into resources(name,category,description,image_url,status,total_quantity,available_quantity,created_at,updated_at) values
('Demo Resource A','Equipment','Reusable example resource that can become equipment, room, venue, service asset, or inventory item.','/sample/resource-a.jpg','ACTIVE',10,8,now(6),now(6)),
('Demo Resource B','Venue','Second resource used by booking, rental, order, and dashboard examples.','/sample/resource-b.jpg','ACTIVE',3,3,now(6),now(6));

insert into announcements(title,content,published,created_at,updated_at) values
('Welcome to the Operations Template','This content module is intentionally generic and ready for customer-specific announcements.',1,now(6),now(6));

insert into banners(title,image_url,link_url,sort_order,enabled,created_at,updated_at) values
('Reusable Operations Template','/sample/banner.jpg','/resources',1,1,now(6),now(6));
