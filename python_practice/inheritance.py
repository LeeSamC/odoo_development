class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def get_description(self):
        return self.name

class Book(Product):
    def __init__(self, name, price, author):
        super().__init__(name, price)
        self.author = author

    def get_description(self):
        return f"{self.name} by {self.author}"

book = Book('Clean code', 100, 'Robert Martin')

print(book.get_description())

