#!/bin/bash
# DebTv Update — ручная / фоновая проверка обновлений
echo "🔄 DebTv Update"
apt update
apt upgrade -y
echo "Обновление завершено."
