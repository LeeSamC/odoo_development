name = 'Clean code'
price = 150.00
quantity = 10
available = True

print(name)
print(price * quantity)

books = ['Clean code', 'Design patterns']

book = {
    'name': 'Clean code',
    'price': 150,
    'available': True
}

print(book['name'])

def calculate_total(price, quantity):
    return price * quantity

total = calculate_total(book['price'], 10)

print(total)

def calculate(price: float, quantity: int) -> float:
    return price * quantity


class Book:
    def __init__(self, name, quantity):
        self.name = name
        self.quantity = quantity

    def borrow(self):
        if self.quantity <= 0:
            raise ValueError('No books available')

        self.quantity -= 1

    def return_book(self):
        self.quantity += 1

book = Book('Clean code', 5)

book.borrow()

print(book.quantity)

book.return_book()

print(book.quantity)