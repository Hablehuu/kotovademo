PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

CREATE TABLE users(
    userid INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(128) NOT NULL UNIQUE,
    pass VARCHAR(512) NULL,
    email VARCHAR(512) NULL
);

INSERT INTO users (userid, username, pass, email) VALUES(1123,'kayttaja1','scrypt:32768:8:1$Rcc3ICZ1wXnYu6pi$5246488c9d26e9502f28a73e70880a1c2146398304c203141a69dfec0baab878a42ce849f109af877a94131af2460cb4b4a3301ff1d46868b02b5681cb651d23','kayttaja1@sposti.fi');
INSERT INTO users (userid, username, pass, email) VALUES(2000,'kayttaja2','scrypt:32768:8:1$KXZmTmhR6QUzKKKY$00c6a61110d258617305b771490522813ae3ec529fa0e8ac3f6f9e4a8ccf47410d4d6cba5d096ffc2ac1b67eed437c61468b7721aff060518bb769195e93d8c0','kayttaja2@sposti.fi');
INSERT INTO users (userid, username, pass, email) VALUES(2538,'admin','scrypt:32768:8:1$tqJbLXvosYsOpUuX$968132b9c959d1a0d0fd8a9d585b7f7c65b448e57511540ddbe5a483e8f39b8543c8c5033eb43bc70149256086f7b237848020a5bd658830a2a0b6e947159a64','admin@sposti.fi');



CREATE TABLE customers(
    customerid INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    customername VARCHAR(128) NOT NULL,
    homeaddress VARCHAR(512) NOT NULL,
    phone VARCHAR(128) NULL,
    email VARCHAR(512) NULL
);

INSERT INTO customers (customerid, customername, homeaddress) VALUES(123, 'asiakas1', 'kotiosoite a 123');
INSERT INTO customers (customerid, customername, homeaddress) VALUES(150, 'asiakas2', 'syrjämaa 1');
INSERT INTO customers (customerid, customername, homeaddress) VALUES(768, 'asiakas3', 'Narnia');


CREATE TABLE jobs(
    orderid INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    startdate DATETIME NOT NULL,
    enddate DATETIME NULL,
    customer INTEGER NOT NULL,
    CONSTRAINT jobs_customer
     FOREIGN KEY (customer)
     REFERENCES customers (customerid)
        ON DELETE NO ACTION
	    ON UPDATE CASCADE
);

INSERT INTO jobs (orderid, startdate, customer) VALUES(5,'2026-12-03 09:00:00',123);
INSERT INTO jobs (orderid, startdate, customer) VALUES(534,'2026-12-03 09:00:00',150);
INSERT INTO jobs (orderid, startdate, customer) VALUES(23,'2026-12-03 11:00:00',768);
INSERT INTO jobs (orderid, startdate, customer) VALUES(100,'2026-12-01 14:00:00',123);
INSERT INTO jobs (orderid, startdate, customer) VALUES(89,'2026-11-30 13:00:00',123);

CREATE TABLE shifts(
    orderid INTEGER NOT NULL,
    userid INTEGER NOT NULL,

    PRIMARY KEY (orderid, userid),
    FOREIGN KEY (orderid)
        REFERENCES jobs (orderid)
        ON DELETE CASCADE,
    FOREIGN KEY (userid)
        REFERENCES users(userid)
        ON DELETE CASCADE
);

INSERT INTO shifts (orderid, userid) VALUES(5,1123);
INSERT INTO shifts (orderid, userid) VALUES(534,2000);
INSERT INTO shifts (orderid, userid) VALUES(23,1123);
INSERT INTO shifts (orderid, userid) VALUES(100,1123);
INSERT INTO shifts (orderid, userid) VALUES(89,1123);


COMMIT;