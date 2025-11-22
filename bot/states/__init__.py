"""
RegistrationFSM - Состояния для регистрации на ивент
Сценарий 1: Участник регистрируется на ивент
"""

from aiogram.fsm.state import State, StatesGroup


class RegistrationFSM(StatesGroup):
    """Состояния для процесса регистрации на ивент"""
    
    # Начальное состояние
    waiting_for_event_selection = State()
    
    # Подтверждение регистрации
    awaiting_registration_confirmation = State()
    
    # Дополнительные действия после регистрации
    awaiting_post_registration_action = State()
    
    # Отмена процесса регистрации
    cancellation_confirmation = State()


class CancelRegistrationFSM(StatesGroup):
    """Состояния для отмены регистрации на ивент"""
    
    # Выбор ивента для отмены
    waiting_for_event_selection = State()
    
    # Подтверждение отмены (первый этап)
    awaiting_cancellation_confirmation = State()
    
    # Подтверждение отмены (второй этап)
    awaiting_final_cancellation_confirmation = State()
    
    # Отмена процесса
    cancellation = State()


class ConfirmationManagementFSM(StatesGroup):
    """Состояния для управления подтверждениями участия"""
    
    # Ожидание выбора ивента для подтверждения
    waiting_for_event_selection = State()
    
    # Подтверждение участия
    awaiting_participation_confirmation = State()
    
    # Выбор варианта ответа
    selecting_confirmation_option = State()


class EventCreationFSM(StatesGroup):
    """Состояния для создания ивента (только для организаторов)"""
    
    # Ввод названия ивента
    waiting_for_event_title = State()
    
    # Ввод даты ивента
    waiting_for_event_date = State()
    
    # Ввод количества участников
    waiting_for_participant_limit = State()
    
    # Загрузка изображения (опционально)
    waiting_for_event_image = State()
    
    # Подтверждение создания ивента
    awaiting_creation_confirmation = State()


class EventEditFSM(StatesGroup):
    """Состояния для изменения ивента (только для организаторов)"""
    
    # Выбор ивента для изменения
    waiting_for_event_selection = State()
    
    # Изменение названия
    editing_event_title = State()
    
    # Изменение даты
    editing_event_date = State()
    
    # Изменение количества участников
    editing_participant_limit = State()
    
    # Изменение изображения
    editing_event_image = State()
    
    # Подтверждение изменений
    awaiting_edit_confirmation = State()
    
    # Просмотр diff изменений
    reviewing_changes = State()


# Маппинг состояний для навигации
STATE_NAVIGATION_MAP = {
    # RegistrationFSM
    "reg_event_selection": RegistrationFSM.waiting_for_event_selection,
    "reg_confirmation": RegistrationFSM.awaiting_registration_confirmation,
    "reg_post_action": RegistrationFSM.awaiting_post_registration_action,
    
    # CancelRegistrationFSM  
    "cancel_event_selection": CancelRegistrationFSM.waiting_for_event_selection,
    "cancel_confirmation": CancelRegistrationFSM.awaiting_cancellation_confirmation,
    "cancel_final": CancelRegistrationFSM.awaiting_final_cancellation_confirmation,
    
    # ConfirmationManagementFSM
    "conf_event_selection": ConfirmationManagementFSM.waiting_for_event_selection,
    "conf_confirmation": ConfirmationManagementFSM.awaiting_participation_confirmation,
    "conf_option": ConfirmationManagementFSM.selecting_confirmation_option,
    
    # EventCreationFSM
    "create_title": EventCreationFSM.waiting_for_event_title,
    "create_date": EventCreationFSM.waiting_for_event_date,
    "create_limit": EventCreationFSM.waiting_for_participant_limit,
    "create_image": EventCreationFSM.waiting_for_event_image,
    "create_confirmation": EventCreationFSM.awaiting_creation_confirmation,
    
    # EventEditFSM
    "edit_selection": EventEditFSM.waiting_for_event_selection,
    "edit_title": EventEditFSM.editing_event_title,
    "edit_date": EventEditFSM.editing_event_date,
    "edit_limit": EventEditFSM.editing_participant_limit,
    "edit_image": EventEditFSM.editing_event_image,
    "edit_confirmation": EventEditFSM.awaiting_edit_confirmation,
    "edit_review": EventEditFSM.reviewing_changes,
}