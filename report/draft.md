# Blockchain Technologies 1: Assignment 1

## 1. Statement of Contribution
Я выполнил проект самостоятельно: написал модуль SHA-256, дерево Меркла, хранение блоков, майнинг (Proof of Work), верификацию цепочки и консольный клиент. Инструменты ИИ использовались только для [укажи честно: консультаций / генерации конкретных строк, помеченных в коде, или "not used"].

## 2. Git Repository
- Repository URL: https://github.com/Orlikkk/blockchain_assignment_1
- Branch: assignment-1
- Last commit hash: <вставишь полный хэш перед финальной сборкой PDF>

## 3. Contribution by Task
| Task | Done by me | Done by others or by tools (which) | Commits |
| :--- | :--- | :--- | :--- |
| 1. Hash function | Полная реализация SHA-256 с нуля | none (или название инструмента) | <hash> |
| 2. Merkle tree | Построение дерева и Merkle proof | none | <hash> |
| 3. Blocks and shared file | Структура блока, genesis-блок, работа с chain.json | none | <hash> |
| 4. Mining (PoW) | Добавление reward и цикл подбора nonce до 00 | none | <hash> |
| 5. Verification | Проверка порядка, prev_hash, Merkle root, hash и 00 | none | <hash> |
| 6. Console client | Интерактивное CLI-меню для нескольких окон | none | <hash> |

## 4. Screenshots
[Скриншоты будут добавлены при оформлении финального PDF]

## 5. Task Explanations

### Task 1. Hash function by hand
- **File & lines:** `sha256_manual/sha256.py`, lines X–Y
- **Code snippet:**
```python
