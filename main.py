import re
import unittest
import uuid


class UsernameException(Exception):
	pass


class PaymentException(Exception):
	pass


class CreditCardException(Exception):
	pass


class Payment:

	def __init__(self, amount, actor, target, note):
		self.id = str(uuid.uuid4())
		self.amount = float(amount)
		self.actor = actor
		self.target = target
		self.note = note

	def render(self):
		return f"{self.actor.username} paid {self.target.username} ${self.amount:.2f} for {self.note}"


class Friendship:
	def __init__(self, user1, user2):
		self.user1 = user1
		self.user2 = user2

	def render(self):
		return f"{self.user1.username} and {self.user2.username} are now friends"


class User:

	def __init__(self, username, credit_card_number = None, balance = 0.0):
		self.credit_card_number = credit_card_number
		self.balance = balance
		self.payments = []
		self.friends = set()
		self.activities = []

		if self._is_valid_username(username):
			self.username = username
		else:
			raise UsernameException('Username not valid.')

	def __hash__(self):
		return hash(self.username)

	def __eq__(self, other):
		if not isinstance(other, User):
			return False
		return self.username == other.username

	def retrieve_activity(self):
		return self.activities

	def add_friend(self, new_friend):
		if new_friend not in self.friends:
			self.friends.add(new_friend)
			new_friend.friends.add(self)
			friendship = Friendship(self, new_friend)
			self.activities.append(friendship)
			new_friend.activities.append(friendship)

	def add_to_balance(self, amount):
		self.balance += amount

	def add_credit_card(self, credit_card_number):
		if self.credit_card_number is not None:
			raise CreditCardException('Only one credit card per user!')

		if self._is_valid_credit_card(credit_card_number):
			self.credit_card_number = credit_card_number

		else:
			raise CreditCardException('Invalid credit card number.')

	def pay(self, target, amount, note):
		if self.username == target.username:
			raise PaymentException('User cannot pay themselves.')
		elif amount <= 0.0:
			raise PaymentException('Amount must be a non-negative number.')

		if self.balance >= amount:
			payment = self.pay_with_balance(target, amount, note)
		else:
			payment = self.pay_with_card(target, amount, note)

		self.payments.append(payment)
		self.activities.append(payment)
		target.activities.append(payment)
		return payment

	def pay_with_card(self, target, amount, note):
		if self.credit_card_number is None:
			raise PaymentException('Must have a credit card to make a payment.')

		self._charge_credit_card(self.credit_card_number)
		payment = Payment(amount, self, target, note)
		target.add_to_balance(amount)

		return payment

	def pay_with_balance(self, target, amount, note) -> Payment:
		self.balance -= amount
		payment = Payment(amount, self, target, note)
		target.add_to_balance(amount)

		return payment

	def _is_valid_credit_card(self, credit_card_number):
		return credit_card_number in ["4111111111111111", "4242424242424242"]

	def _is_valid_username(self, username):
		return re.match('^[A-Za-z0-9_\\-]{4,15}$', username)

	def _charge_credit_card(self, credit_card_number):
		# magic method that charges a credit card thru the card processor
		pass


class MiniVenmo:
	def __init__(self):
		self.users = set()
	def create_user(self, username, balance):
		user = User(username, balance=balance)
		self.users.add(user)
		return user

	def render_feed(self, feed):
		for item in feed:
			print(item.render())

	@classmethod
	def run(cls):
		venmo = cls()

		bobby = venmo.create_user("Bobby", 5.00)
		bobby.add_credit_card("4111111111111111")
		carol = venmo.create_user("Carol", 10.00)
		carol.add_credit_card("4242424242424242")
		try:
			# should complete using balance
			bobby.pay(carol, 5.00, "Coffee")

			# should complete using card
			carol.pay(bobby, 15.00, "Lunch")
		except PaymentException as e:
			print(e)

		feed = bobby.retrieve_activity()
		venmo.render_feed(feed)

		bobby.add_friend(carol)
		
		# Render updated feed
		venmo.render_feed(bobby.retrieve_activity())


class TestUser(unittest.TestCase):

	def test_user_creation(self):
		user = User("Bobby", balance=5.00)
		self.assertEqual(user.username, "Bobby")
		self.assertEqual(user.balance, 5.00)

	def test_invalid_username(self):
		with self.assertRaises(UsernameException):
			User("Bo")

	def test_add_credit_card(self):
		user = User("Bobby")
		user.add_credit_card("4111111111111111")
		self.assertEqual(user.credit_card_number, "4111111111111111")
		
		with self.assertRaises(CreditCardException):
			user.add_credit_card("4242424242424242")

	def test_pay_with_balance(self):
		bobby = User("Bobby", balance=10.00)
		carol = User("Carol", balance=0.00)
		bobby.pay(carol, 5.00, "Coffee")
		self.assertEqual(bobby.balance, 5.00)
		self.assertEqual(carol.balance, 5.00)

	def test_pay_with_card(self):
		bobby = User("Bobby", balance=0.00)
		bobby.add_credit_card("4111111111111111")
		carol = User("Carol", balance=0.00)
		bobby.pay(carol, 5.00, "Lunch")
		self.assertEqual(bobby.balance, 0.00)
		self.assertEqual(carol.balance, 5.00)

	def test_add_friend(self):
		bobby = User("Bobby")
		carol = User("Carol")
		bobby.add_friend(carol)
		self.assertIn(carol, bobby.friends)
		self.assertIn(bobby, carol.friends)
		self.assertTrue(any(isinstance(a, Friendship) for a in bobby.activities))

	def test_mini_venmo(self):
		"""Main test of the problem"""
		MiniVenmo.run()


if __name__ == '__main__':
	unittest.main()
