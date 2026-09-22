class course : 
    def __init__(self, course_title : str, course_id : str, credit_hours : int) :
        self.course_title : str = course_title
        self.course_id : str = course_id 
        self.credit_hours : int = credit_hours

    def __str__ (self) -> str :
        return f'{self.course_id} {self.course_title} {self.credit_hours}'

    def __repr__(self):
        return self.course_title
    
    def set_course_title(self, course_title : str) : 
        self.course_title = course_title

    def set_course_id(self, course_id : str) : 
        self.course_id = course_id

    def set_credit_hours(self, credit_hours : int) : 
        self.credit_hours = credit_hours

    def get_course_title(self) -> str : 
        return self.course_title 

    def get_course_id(self) -> str : 
        return self.course_id 

    def get_credit_hours(self) -> int : 
        return self.credit_hours