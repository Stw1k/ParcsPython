import Pyro4
import random

# Це магія Pyro4 - робимо клас доступним для мережі
@Pyro4.expose
class PollardWorker(object):
    
    def solve(self, n, c_param):
        """
        Алгоритм Полларда-Ро.
        n: число для факторизації
        c_param: параметр для зміни випадкової послідовності (щоб різні воркери шукали по-різному)
        """
        print(f"Worker started processing: n={n}, c={c_param}")
        
        if n % 2 == 0:
            return 2
            
        x = 2
        y = 2
        d = 1
        
        # Функція: f(x) = (x^2 + c) % n
        while d == 1:
            x = (x * x + c_param) % n
            
            # y рухається вдвічі швидше
            y = (y * y + c_param) % n
            y = (y * y + c_param) % n
            
            d = self.gcd(abs(x - y), n)
            
            if d == n:
                # Невдача з цим параметром c
                return None
        
        print(f"Factor found: {d}")
        return d

    def gcd(self, a, b):
        while b:
            a, b = b, a % b
        return a

# Запуск сервера воркера
if __name__ == "__main__":
    daemon = Pyro4.Daemon(host="0.0.0.0", port=9090)                
    uri = daemon.register(PollardWorker)   
    
    print("Worker is running...")
    print("URI:", uri)      
    
    daemon.requestLoop()