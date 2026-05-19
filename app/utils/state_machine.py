from transitions import Machine
from app.exceptions import InvalidStateTransition
from app.models.order import OrderStatus

class OrderStateMachine:
    states = ['pending', 'processing', 'shipped', 'delivered', 'cancelled']

    transitions = [
        {'trigger': 'start_processing', 'source': 'pending', 'dest': 'processing'},
        {'trigger': 'ship', 'source': 'processing', 'dest': 'shipped'},
        {'trigger': 'deliver', 'source': 'shipped', 'dest': 'delivered'},
        {'trigger': 'cancel', 'source': ['pending', 'processing'], 'dest': 'cancelled'},
    ]

    def __init__(self, order):
        self.order = order
        self.machine = Machine(
            model=self,
            states=self.states,
            transitions=self.transitions,
            initial=order.status.value,
            before_state_change='before_transition'
        )

    def before_transition(self, *args, **kwargs):
        if self.order.status == OrderStatus.DELIVERED:
            raise InvalidStateTransition("Нельзя изменить доставленный заказ")