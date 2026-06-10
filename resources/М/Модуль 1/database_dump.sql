BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS "categories" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL UNIQUE,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "manufacturers" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL UNIQUE,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "products" (
	"id"	INTEGER,
	"photo_path"	TEXT,
	"name"	TEXT NOT NULL,
	"category_id"	INTEGER NOT NULL,
	"description"	TEXT,
	"manufacturer_id"	INTEGER NOT NULL,
	"supplier"	TEXT,
	"price"	REAL NOT NULL CHECK("price" >= 0),
	"unit"	TEXT,
	"quantity"	INTEGER NOT NULL CHECK("quantity" >= 0),
	"discount"	INTEGER DEFAULT 0 CHECK("discount" >= 0 AND "discount" <= 100),
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("category_id") REFERENCES "categories"("id"),
	FOREIGN KEY("manufacturer_id") REFERENCES "manufacturers"("id")
);
CREATE TABLE IF NOT EXISTS "roles" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL UNIQUE,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "users" (
	"id"	INTEGER,
	"login"	TEXT NOT NULL UNIQUE,
	"password"	TEXT NOT NULL,
	"full_name"	TEXT NOT NULL,
	"role_id"	INTEGER NOT NULL,
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("role_id") REFERENCES "roles"("id") ON DELETE CASCADE
);
INSERT INTO "categories" VALUES (1,'Пиломатериалы');
INSERT INTO "categories" VALUES (2,'Крепеж');
INSERT INTO "categories" VALUES (3,'Лакокрасочные');
INSERT INTO "categories" VALUES (4,'Сантехника');
INSERT INTO "categories" VALUES (5,'Электротовары');
INSERT INTO "categories" VALUES (6,'Инструмент');
COMMIT;
