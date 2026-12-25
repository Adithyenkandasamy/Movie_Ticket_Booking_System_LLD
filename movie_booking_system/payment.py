"""Strategy pattern for payment processing."""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod

from movie_booking_system.exceptions import PaymentFailedError
from movie_booking_system.models import PaymentDetails


class PaymentStrategy(ABC):
    @abstractmethod
    def pay(self, amount: float) -> PaymentDetails:
        pass


class CreditCardPayment(PaymentStrategy):
    def __init__(self, card_last4: str, should_succeed: bool = True) -> None:
        self._card_last4 = card_last4
        self._should_succeed = should_succeed

    def pay(self, amount: float) -> PaymentDetails:
        if not self._should_succeed:
            raise PaymentFailedError(f"Credit Card (*{self._card_last4}) payment declined")
        return PaymentDetails(
            payment_id=str(uuid.uuid4()),
            method=f"CREDIT_CARD(*{self._card_last4})",
            amount=amount,
        )


class UpiPayment(PaymentStrategy):
    def __init__(self, upi_id: str, should_succeed: bool = True) -> None:
        self._upi_id = upi_id
        self._should_succeed = should_succeed

    def pay(self, amount: float) -> PaymentDetails:
        if not self._should_succeed:
            raise PaymentFailedError(f"UPI ({self._upi_id}) payment failed")
        return PaymentDetails(
            payment_id=str(uuid.uuid4()),
            method=f"UPI({self._upi_id})",
            amount=amount,
        )


class NetbankingPayment(PaymentStrategy):
    def __init__(self, bank_name: str, should_succeed: bool = True) -> None:
        self._bank_name = bank_name
        self._should_succeed = should_succeed

    def pay(self, amount: float) -> PaymentDetails:
        if not self._should_succeed:
            raise PaymentFailedError(f"Netbanking ({self._bank_name}) payment failed")
        return PaymentDetails(
            payment_id=str(uuid.uuid4()),
            method=f"NETBANKING({self._bank_name})",
            amount=amount,
        )
