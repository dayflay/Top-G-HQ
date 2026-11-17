import sys
sys.path.insert(0, "./document_evaluation")
sys.path.insert(0, "./Data Extrapolation")
sys.path.insert(0, "./mailbot")


import evaluate
import extrapolator 
import bot
import email

import queue
import time
import threading 

active_threads : list[threading.Thread] = []

MAX_THREADS : int = 1 # due to memory usage of local llm this must be low
CHECK_WORK_FREQUENCY : int = 1
RUN : bool = True

class work_thread (threading.Thread) : 
    def __init__(self, name, content) : 
        self._name : str = name
        self._content = content
        self._message = content["msg"] 
        self._attachments = content["attachments"]

        self._outbound_item = {
            "original_msg": self._message,
            "sender" : content["sender"],
            "subject": "Course Equivalency Results",
            "content": None, # Message body text goes here 
            "attachments" : self._attachments
        }

        self._evaluated_courses = []


        super().__init__(name=name)

    def do_work(self) : 
        """Work function that takes email as input and ultimately sends response email to sender"""
        # Extrapolate pdf
        # Evaluate 

        print(self._attachments)
        transient_form_filepath = self._attachments[0] #TODO  get from email bot

        try : 
            courses_to_evaluate = extrapolator.extrapolate(transient_form_filepath) # Returns only the courses that did not have a listed equivalency on the form

        except Exception : 
            print(f"Failed to process email from {self._outbound_item['sender']}")
            self._outbound_item["content"] = "Unfortunately, we encountered an error processing your course evaluation request."
            return 

        for i, course in enumerate(courses_to_evaluate) : 
            syllabus_file_path = self._attachments[i + 1] # TODO get file from email bot, currently assumes first attachment is transient form and second is the syllabus. 
                                                      #Currently only supports one missing class, but can be extended by assuming any more files are the subsequent syllabi

 
            try : 
                equiv_course, equiv_percent = evaluate.evaluate(syllabus_file_path)

                self._evaluated_courses.append(f"""
                                                Original Course : {course} 
                                                Most similar course : {equiv_course} : {equiv_percent}%
                                            """)
            except Exception : 
                self._evaluated_courses.append(f"Unfortunately, we failed to evaluate course {course}.")

        self._outbound_item["content"] = "\n\n".join(self._evaluated_courses)
        
    def run(self) : 
        try : 
            self.do_work()
        except Exception : 
            self._outbound_item["content"] = "Unfortunately we were unable to provess your request at this time"

        print("put outbound item")
        bot.outbound_queue.put(self._outbound_item)
        print(bot.outbound_queue.qsize())

def check_threads_finished():
    for thread in active_threads[:]:
        if not thread.is_alive():
            thread.join()
            active_threads.remove(thread)


def main():
    # Start email bot components.
    poller = threading.Thread(
        target=bot.poll_inbox,
        name="EmailPoller"
    )

    smtp_workers = [
        threading.Thread(
            target=bot.send_replies,
            name=f"SMTPWorker-{i}"
        )
        for i in range(bot.NUM_WORKERS)
    ]

    poller.start()

    for worker in smtp_workers:
        worker.start()

    try:
        while True:
            check_threads_finished()

            if len(active_threads) < MAX_THREADS:
                try:
                    # Get work and dispatch new thread to handle it
                    work_item = bot.inbound_queue.get_nowait()

                    thread = work_thread(
                        "CourseEvaluation",
                        work_item
                    )

                    active_threads.append(thread)
                    thread.start()

                except queue.Empty:
                    pass
            time.sleep(CHECK_WORK_FREQUENCY)

    except KeyboardInterrupt:
        print("Shutting down...")

    finally:
        bot.stop_event.set()

        poller.join()

        # Wait for currently running NLP jobs.
        for thread in active_threads:
            thread.join()

        # Allow SMTP workers to finish sending queued responses.
        bot.outbound_queue.join()

        for worker in smtp_workers:
            worker.join()


if __name__ == "__main__":
    main()
    """
    mock_msg = email.message.EmailMessage()
    mock_msg["From"] = "student@example.com"
    mock_msg["Subject"] = "Course Evaluation Request"

    mock_work_item = {
    "msg": mock_msg,
    "sender": "student@example.com",
    "subject": "Course Evaluation Request",
    "attachments": [
        "Data Extrapolation/files/other/test_transient_form.pdf",
        "Data Extrapolation/files/test_syllabi/Math 220 Pezzimenti SP2025.pdf"
    ]
    }

    bot.inbound_queue.put(mock_work_item)
    
    while True:
        check_threads_finished()

        if len(active_threads) < MAX_THREADS:
            try:
                # Get work and dispatch new thread to handle it
                work_item = bot.inbound_queue.get_nowait()

                thread = work_thread(
                    "CourseEvaluation",
                    work_item
                )

                active_threads.append(thread)
                thread.start()

            except queue.Empty:
                pass
        time.sleep(CHECK_WORK_FREQUENCY)
    """