/* Astro Pitch Database - SQL code to create the tables
   INFO8021 - Andrew White (R00253860)
   Run automatically by initialise_db.py */

--drop the tables first so the script can be run again (reverse order because of the foreign keys)
drop table if exists review cascade;
drop table if exists users cascade;
drop table if exists pitch cascade;
drop table if exists facility cascade;

--create facility table (a sports centre that owns one or more pitches)
create table if not exists facility(
facility_id varchar(10) not null primary key,
facility_name varchar(50) not null,
address varchar(100) not null
);

--create pitch table (main table: each astro pitch at a facility)
create table if not exists pitch(
pitch_id varchar(10) not null primary key,
pitch_name varchar(30) not null,
pitch_size varchar(10) not null check (pitch_size in ('5-a-side', '7-a-side', '9-a-side', '11-a-side')),
max_players int not null check (max_players > 0),
opening_time time not null,
closing_time time not null,
facility_id varchar(10) not null,
foreign key (facility_id) references facility(facility_id) on update cascade on delete cascade,
check (closing_time > opening_time)
);

--create users table (called users because user is a reserved word in postgreSQL)
--password is varchar(255) so it can hold the hashed password
create table if not exists users(
user_id varchar(15) not null primary key,
username varchar(30) not null unique,
email varchar(50) not null unique,
password varchar(255) not null
);

--create review table (a user's rating and comment for a pitch)
create table if not exists review(
review_id varchar(10) not null primary key,
rating int not null check (rating between 1 and 5),
comment varchar(255),
review_date date not null default current_date,
user_id varchar(15) not null,
pitch_id varchar(10) not null,
foreign key (user_id) references users(user_id) on update cascade on delete cascade,
foreign key (pitch_id) references pitch(pitch_id) on update cascade on delete cascade
);

--create indexes on the foreign keys and the columns used by the search features
create index if not exists idx_pitch_facility on pitch(facility_id);
create index if not exists idx_pitch_hours on pitch(opening_time, closing_time);
create index if not exists idx_pitch_players on pitch(max_players);
create index if not exists idx_review_pitch on review(pitch_id);
create index if not exists idx_review_user on review(user_id);
