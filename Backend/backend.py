import sys
sys.path.insert(0, "./document_evaluation")
sys.path.insert(0, "./Data Extrapolation")
sys.path.insert(0, "./mailbot")


import evaluate
import extrapolator 
import bot

import queue
import time
import threading 

active_threads : list[threading.Thread] = []

MAX_THREADS : int = 1 # due to memory usage of local llm this must be low
CHECK_WORK_FREQUENCY : int = 1
RUN : bool = True

class work_thread (threading.Thread) : 
    def __init__(self, name, message) : 
        self._name : str = name
        self._message = message 
        self._done : bool = False

        super().__init__(name=name)

    def do_work(self) : 
        # Extrapolate pdf
        # Evaluate 
        courses_to_evaluate = extrapolator.extrapolate()

        for course in courses_to_evaluate : 
            syllabus_file_path = None # TODO get file from email bot

            equiv_course, equiv_percent = evaluate.evaluate(f"Worker",syllabus_file_path)

            print(equiv_course, equiv_percent)

    def run(self) : 
        self.do_work()
        self._done = True

def check_threads_finished() : 
    for thread in active_threads : 
        if thread._done() : 
            thread.join()
            active_threads.remove(thread )

if __name__ == "__main__" : 
    while RUN : 
        if bot.work_q.qsize() > 0 : 
            if len(active_threads) < MAX_THREADS : 
                # Dispatch thread to evaluate transient form from email bot 
                thread = work_thread(bot.work_q.get())
                thread.start()
                active_threads.append(thread)
            else : 
                # Too many active threads, wait for one to finish
                pass 

        print("Check")
        check_threads_finished()
        time.sleep(CHECK_WORK_FREQUENCY)



