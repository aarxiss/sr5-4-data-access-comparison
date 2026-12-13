CREATE TABLE Clients (
    Id INTEGER PRIMARY KEY,
    Name TEXT NOT NULL,
    Country TEXT NOT NULL,
    Email TEXT NOT NULL UNIQUE
);

INSERT INTO Clients (Id, Name, Country, Email) VALUES
(1, 'Олена Коваль', 'Україна', 'olena@example.test'),
(2, 'Іван Петренко', 'Україна', 'ivan@example.test'),
(3, 'Marta Nowak', 'Польща', 'marta@example.test'),
(4, 'Марія Шевченко', 'Україна', 'maria@example.test'),
(5, 'John Smith', 'Велика Британія', 'john@example.test');

-- Однаковий параметризований запит для перевірки результату трьох підходів.
SELECT Id, Name, Country, Email
FROM Clients
WHERE Country = 'Україна'
ORDER BY Name;
