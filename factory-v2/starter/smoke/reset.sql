-- Demo-only, executed explicitly through the owned local Compose database.
-- Builder extends this transaction for its own domain tables and seed baseline.
start transaction;
delete from user_roles;
delete from role_permissions;
delete from users;
delete from roles;
delete from permissions;
insert into permissions(id,code,description) values (1,'USER_MANAGE','Manage user accounts');
insert into roles(id,code,name,description) values (1,'ADMIN','Administrator','Demo administrator'),(2,'USER','User','Demo user');
insert into role_permissions(role_id,permission_id) values (1,1);
insert into users(id,username,email,password_hash,display_name,enabled,created_at,updated_at) values
(1,'admin','admin@example.test','$2a$10$dy60VRRkEzSbHgIshTu7XenFGbl/BtfS8NafJxQGoAxm6xxE/8Tme','Demo administrator',1,'2026-01-01','2026-01-01'),
(2,'user','user@example.test','$2a$10$m9Q0ObDIhVcmlKuW85eBdechbvlGYQYSve3ZiDxjEvLvF7A1np7EK','Demo user',1,'2026-01-01','2026-01-01');
insert into user_roles(user_id,role_id) values (1,1),(2,2);
commit;
