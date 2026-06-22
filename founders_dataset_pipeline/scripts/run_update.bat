@echo off
:: FoundersCompass RAG Update Wrapper
:: Runs the Python update script and logs output

cd /d d:\FoundersCompass\founders_dataset_pipeline

echo [%DATE% %TIME%] Starting RAG Update... >> logs\update_log.txt

:: Run the update script using the virtual environment python
d:\FoundersCompass\.venv\Scripts\python.exe scripts\run_live_rag_update.py >> logs\update_log.txt 2>&1

echo [%DATE% %TIME%] Update Finished. >> logs\update_log.txt
echo ---------------------------------------- >> logs\update_log.txt
