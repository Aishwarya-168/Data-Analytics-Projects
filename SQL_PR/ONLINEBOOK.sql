create database onlinebookstore;
use onlinebookstore;
-- Import Books.csv, Customers.csv and Orders.csv as tables with the same names, then run this script.

select * from Books;
select * from Customers;
select * from Orders;

--------------------------------------------------------------- -- QUESTIONS--------------------------------------------------------------------

-- 1) Retrieve all books in the "Fiction" genre:
select * from Books 
where Genre="Fiction";

-- 2) Find books published after the year 1950:
select * from Books
where Published_Year>1950;

-- 3) List all customers from Canada:
select * from Customers
where country="Canada";

-- 4) Show orders placed in November 2023:
select * from Orders
where Order_Date between "2023-11-01" and "2023-11-30";

-- 5) Retrieve the total stock of books available:
select sum(stock) as Total_Stock
from Books;

-- 6) Find the details of the most expensive books:
select * from Books 
order by Price Desc
limit 1;

-- 7) Show all customers who ordered more than 1 quantity of a book:
select * from Orders
where quantity>1;

-- 8) Retrieve all orders where the total amount exceeds $20:
select * from Orders
where total_amount>20;

-- 9) List all genres available in the books table:
select distinct Genre from Books;

-- 10) Find the book with the lowest stock
select * from Books 
order by stock
limit 1;

-- 11) Calculate the total revenue generated from all orders:
select sum(total_amount) as Revenue
from Orders;

-- 12) Retrieve the total number of books sold for each genre:
select b.Genre, sum(o.Quantity) as Total_Books_sold
from Orders o
join Books b on o.book_id=b.book_id
group by b.Genre;

-- 13) Find the average price of books in the "Fantasy" genre:
select avg(price) as Average_Price
from Books
where Genre="Fantasy";

-- 14) List customers who have placed at least 2 orders:
select o.customer_id, c.name,count(o.Order_id) as ORDER_COUNT
from Orders o
join Customers c on o.customer_id=c.customer_id 
group by o.customer_id,c.name
Having count(Order_id)>=2;

-- 15) Find the most frequently ordered book:
select o.Book_ID,b.title,count(o.Order_id) as ORDER_COUNT
from Orders o
join Books b on o.Book_id=b.Book_ID
group by o.Book_ID,b.title
order by ORDER_COUNT desc Limit 1;

-- 16) Show the top 3 most expensive books of "Fantasy" Genre:
select * from Books
where Genre="Fantasy"
order by price desc limit 3;

-- 17) Retrieve the total quantity of books sold by each author:
select b.author, sum(o.quantity) as Total_Books_Sold
from Orders o
join Books b on o.Book_ID=b.Book_ID
group by b.author;

-- 18) List the cities where customers who spent over $30 are located:
select distinct c.city
from Orders o
join Customers c on o.customer_id=c.customer_id
where o.total_amount > 30;

-- 19) Find the customer who spent the most on orders:
select c.customer_id, c.name, sum(o.total_amount) as Total_Spent
from Orders o
join Customers c on o.customer_id=c.customer_id
group by c.customer_id, c.name
order by Total_Spent desc limit 1;

--------------------------------------------- -- ADVANCED ANALYSIS ---------------------------------------------

-- 20) Join all three tables: revenue by customer country and book genre
select c.Country, b.Genre, round(sum(o.Total_Amount),2) as Revenue
from Orders o
join Customers c on o.Customer_ID=c.Customer_ID
join Books b on o.Book_ID=b.Book_ID
group by c.Country, b.Genre
order by Revenue desc limit 10;

-- 21) Monthly revenue and change from the previous month (CTE + LAG)
with monthly as (
  select date_format(Order_Date,'%Y-%m') as Order_Month, sum(Total_Amount) as Revenue
  from Orders
  group by date_format(Order_Date,'%Y-%m')
)
select Order_Month, round(Revenue,2) as Revenue,
       round(Revenue - lag(Revenue) over (order by Order_Month),2) as Change_From_Previous
from monthly
order by Order_Month;

-- 22) Top 3 books by revenue in each genre (CTE + RANK)
with book_sales as (
  select b.Genre, b.Book_ID, b.Title, sum(o.Total_Amount) as Revenue
  from Orders o
  join Books b on o.Book_ID=b.Book_ID
  group by b.Genre, b.Book_ID, b.Title
),
ranked as (
  select *, rank() over (partition by Genre order by Revenue desc) as Genre_Rank
  from book_sales
)
select Genre, Title, round(Revenue,2) as Revenue, Genre_Rank
from ranked
where Genre_Rank<=3
order by Genre, Genre_Rank;

-- 23) Share of total revenue by genre
select b.Genre, round(sum(o.Total_Amount),2) as Revenue,
       round(100*sum(o.Total_Amount)/sum(sum(o.Total_Amount)) over (),1) as Revenue_Percent
from Orders o
join Books b on o.Book_ID=b.Book_ID
group by b.Genre
order by Revenue desc;
