"""
Структура тестов для Telegram-бота через Pyrogram
Тестирование всех 7 сценариев
"""

# Тесты разбиты на отдельные файлы по сценариям
# Каждый файл содержит тесты для одного конкретного сценария

# Список всех тестовых файлов:
# - test_scenario_1_registration.py    # Регистрация участника на ивент
# - test_scenario_2_user_events.py     # Просмотр участником своих ивентов  
# - test_scenario_3_cancellation.py    # Отмена регистрации
# - test_scenario_4_preliminary_conf.py # Предварительное подтверждение участия
# - test_scenario_5_confirmation_mgmt.py # Управление подтверждениями
# - test_scenario_6_event_creation.py   # Создание ивента организатором
# - test_scenario_7_event_editing.py    # Изменение ивента организатором

# Дополнительные тесты:
# - test_keyboards.py                  # Тестирование клавиатур
# - test_states.py                     # Тестирование FSM состояний
# - test_validators.py                 # Тестирование валидаторов
# - test_decorators.py                 # Тестирование декораторов