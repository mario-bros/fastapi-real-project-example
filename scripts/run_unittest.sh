cd /home/ubuntu/insights/bgm-revamp/bgm-revamp-service
poetry run pytest tests/app/bgm/services/test_api_scenario1.py --user_profile='normal' > tests/results/test_api_scenario1.txt
poetry run pytest tests/app/bgm/services/test_api_scenario2.py --user_profile='normal' > tests/results/test_api_scenario2.txt
poetry run pytest tests/app/bgm/services/test_api_scenario3.py --user_profile='normal' > tests/results/test_api_scenario3.txt
poetry run pytest tests/app/bgm/services/test_api_scenario4.py --user_profile='normal' > tests/results/test_api_scenario4.txt
poetry run pytest tests/app/bgm/services/test_api_scenario5.py --user_profile='normal' > tests/results/test_api_scenario5.txt
poetry run pytest tests/app/bgm/services/test_api_scenario6.py --user_profile='normal' > tests/results/test_api_scenario6.txt
poetry run pytest tests/app/bgm/services/test_api_scenario7.py --user_profile='normal' > tests/results/test_api_scenario7.txt
poetry run pytest tests/app/bgm/services/test_api_scenario8.py --user_profile='normal' > tests/results/test_api_scenario8.txt
poetry run pytest tests/app/bgm/services/test_api_scenario9.py --user_profile='normal' > tests/results/test_api_scenario9.txt
poetry run pytest tests/app/bgm/services/test_api_scenario10.py --user_profile='normal' > tests/results/test_api_scenario10.txt
poetry run pytest tests/app/bgm/services/test_api_scenario11.py --user_profile='normal' > tests/results/test_api_scenario11.txt
poetry run pytest tests/app/bgm/services/test_api_scenario12.py --user_profile='normal' > tests/results/test_api_scenario12.txt
poetry run pytest tests/app/bgm/services/test_api_scenario13.py --user_profile='normal' > tests/results/test_api_scenario13.txt
poetry run pytest tests/app/bgm/services/test_api_scenario14.py --user_profile='normal' > tests/results/test_api_scenario14.txt
poetry run pytest tests/app/bgm/services/test_api_scenario15.py --user_profile='normal' > tests/results/test_api_scenario15.txt
poetry run pytest tests/app/bgm/services/test_api_scenario16.py --user_profile='normal' > tests/results/test_api_scenario16.txt
poetry run pytest tests/app/bgm/services/test_api_scenario17.py --user_profile='normal' > tests/results/test_api_scenario17.txt
poetry run pytest tests/app/bgm/services/test_authorization.py --user_profile='normal' > tests/results/test_authorization.txt
poetry run pytest tests/app/bgm/services/test_risk_level_history.py --user_profile='normal' > tests/results/test_risk_level_history.txt
poetry run pytest tests/app/client/services/test_measurement_callback.py --user_profile='normal' > tests/results/test_measurement_callback.txt
poetry run pytest tests/app/client/services/test_unsubscribe_measurement_callback.py --user_profile='normal' > tests/results/test_unsubscribe_measurement_callback.txt

# poetry run pytest tests/ --user_profile='normal'
# poetry run pytest tests/ --user_profile='abnormal'
# poetry run pytest tests/ --user_profile='none'