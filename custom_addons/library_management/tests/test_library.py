from odoo.tests.common import TransactionCase
from odoo.exceptions import UserError, ValidationError

class TestLibrary(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.book = cls.env["library.book"].sudo().create({
            "name": "Test Book",
            "price": 100
        })

        cls.member = cls.env["res.partner"].sudo().create({
            "name": "Test Member"
        })

        cls.loan = cls.env["library.loan"].sudo()


    def test_book_price_validation(self):
        with self.assertRaises(ValidationError):
            self.env["library.book"].sudo().create({
                "name": "Invalid Book",
                "price": -100
            })

    def test_discount_calculation(self):
        self.book.write({
            "price": 200,
            "discount": 10
        })

        self.assertAlmostEqual(
            self.book.final_price,
            100
        )

    def test_borrow_book(self):
        loan = self.Loan.create({
            "book_id": self.book.id,
            "member_id": self.member.id
        })

        loan.action_borrow()

        self.assertEqual(
            loan.state,
            "borrowed"
        )

        self.assertFalse(
            self.book.available
        )

    def test_return_book(self):
        loan = self.Loan.create({
            "book_id": self.book.id,
            "member_id": self.member.id
        })

        loan.action_borrow()
        loan.action_return()

        self.assertEqual(
            loan.state,
            "returned"
        )

        self.assertTrue(
            self.book.available
        )

    def test_prevent_double_borrowing(self):
        first_loan = self.Loan.create({
            "book_id": self.book.id,
            "member_id": self.member.id
        })

        second_loan = self.Loan.create({
            "book_id": self.book.id,
            "member_id": self.member.id
        })

        first_loan.action_borrow()

        with self.assertRaises(UserError):
            second_loan.action_borrow()

    def test_invalid_status_transition(self):
        loan = self.Loan.create({
            "book_id": self.book.id,
            "member_id": self.member.id
        })

        with self.assertRaises(UserError):
            loan.action_return()

    def test_cannot_delete_active_loan(self):
        loan = self.Loan.create({
            "book_id": self.book.id,
            "member_id": self.member.id
        })

        loan.action_borrow()

        with self.assertRaises(UserError):
            loan.unlink()