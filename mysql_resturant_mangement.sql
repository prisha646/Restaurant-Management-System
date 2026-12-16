create database restaurant_management;
use restaurant_management;
create table customers(
customer_id int primary key	 auto_increment,
customer_name varchar(100),
phone varchar(15),
address varchar(200)
);

create table Menu(
item_id int primary key	auto_increment,
item_name varchar(100),
category varchar(50),
price decimal(10,2)
);

create table orders(
order_id int primary key auto_increment,
customer_id int,
order_date Datetime default current_timestamp,
total_amount decimal(10,2),
foreign key (customer_id) references customers(customer_id)
);

create table order_details(
detail_id int primary key auto_increment,
order_id int,
item_id int,
quantity int,
subtotal decimal(10,2),
foreign key(order_id) references orders (order_id),
foreign key (item_id) references Menu(item_id)
);

create table payments(
payment_id int primary key auto_increment,
order_id int,
amount decimal(10,2),
payment_method varchar(50),
payment_status varchar(30),
foreign key (order_id) references orders(order_id)
);
use restaurant_management;
show tables;

insert into Menu (item_name,category,price) values	
('Momos','Fast Food','100'),
('pizza','Fast Food','250'),
('Burger','Fast Food','120'),
('pasta','Italian','180'),
('Biryani','Indian','200'),
('Sandwich','Snacks','100'),
('French fries','Snacks','90'),
('Cold Coffee','Beverages','250');

insert into customers(customer_name,phone,address)values
('Rahul','9876543210','Noida'),
('Priya','9876543211','Delhi'),
('Aman','9878543212','Ghaziabad'),
('Neha','9876543214','Noida'),
('Rohit','9878544215','Delhi');

select * from customers;

-- Add Order --
insert into orders
(customer_id , total_amount)
values
(1,290);

-- Add items in  Order Details --
insert into order_details
(order_id,item_id,quantity,subtotal)
values
(1,1,2,200),
(1,7,1,90);

-- Add Payments -- 
insert into payments 
(order_id , amount , payment_method,Payment_status)
values
(1,290,'UPI','Paid');
select * from Menu;

select * from orders;
select * from payments;
UPDATE orders
SET total_amount = (
    SELECT COALESCE(SUM(subtotal), 0)
    FROM order_details
    WHERE order_details.order_id = orders.order_id
);






   


 
