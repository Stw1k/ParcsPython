import Pyro4
import time
import threading

def solve_part_of_list(worker_uri, numbers, results, worker_id):
    """Ця функція бере свій шматок чисел і відправляє їх конкретному воркеру"""
    try:
        print(f"   -> Worker {worker_id} connecting to {worker_uri}...")
        worker = Pyro4.Proxy(worker_uri)
        
        for num in numbers:
            # c=1 - стандартний параметр
            res = worker.solve(num, 1)
            if res is not None:
                results.append((num, res))
                print(f"   <- Worker {worker_id} finished {num}: found {res}")
                
    except Exception as e:
        print(f"Error on worker {worker_id}: {e}")

def main():
    # === НАЛАШТУВАННЯ ===
    
    # Список воркерів (URI з AWS).
   
    worker_uris = [
        "PYRO:obj_dea734a87bc3408191bae77e9e59ece4@51.20.7.106:9090", 
        "PYRO:obj_b66fcdcf65104fde86fe7717f878e6bd@13.48.58.241:9090",
        "PYRO:obj_28a499950ce54cb5acc8e01834482aab@13.61.10.232:9090"
    ]
    
    # Число для факторизації (однакове, але ми його повторимо 12 разів)
    # Це імітує велике навантаження (пакетну обробку даних)
    base_number = 11111111111111111 
    
    # Створюємо список із 12 задач
    tasks = [base_number] * 12
    
    # =====================

    if not worker_uris:
        print("No workers defined!")
        return

    num_workers = len(worker_uris)
    print(f"\n=== STARTING PROCESS on {num_workers} WORKER(S) ===")
    print(f"Total tasks to solve: {len(tasks)}")
    
    start_time = time.time()
    
    threads = []
    results = []
    
    # Розподіляємо список задач між воркерами
    # Якщо 12 задач і 3 воркери -> кожен отримає по 4 задачі
    chunk_size = len(tasks) // num_workers
    
    for i in range(num_workers):
        # Вирізаємо шматок списку для цього воркера
        # Останній воркер забирає все, що залишилось (якщо не ділиться націло)
        start_index = i * chunk_size
        if i == num_workers - 1:
            end_index = len(tasks)
        else:
            end_index = (i + 1) * chunk_size
            
        worker_tasks = tasks[start_index:end_index]
        
        # Запускаємо потік для цього воркера
        t = threading.Thread(target=solve_part_of_list, args=(worker_uris[i], worker_tasks, results, i+1))
        t.start()
        threads.append(t)
        
    # Чекаємо завершення всіх потоків
    for t in threads:
        t.join()
        
    duration = time.time() - start_time
    
    print(f"\n=== DONE ===")
    print(f"Total results found: {len(results)}")
    print(f"Time taken: {duration:.4f} seconds")

if __name__ == "__main__":
    main()