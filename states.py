from aiogram.fsm.state import State, StatesGroup


class SupportState(StatesGroup):
    waiting_for_help_message = State()


class TranslatorState(StatesGroup):
    waiting_for_translation = State()
