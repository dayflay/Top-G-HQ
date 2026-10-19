import course 

class transfer_course(course.course) : 
    def __init__(self, course_title : str, course_id : str, credit_hours : int, approval_type : str) : 
        super().__init__(course_title, course_id, credit_hours)
        self.approval_type : str = approval_type

    def __str__(self) : 
         return f'{self.course_id} {self.course_title} {self.credit_hours} {self.approval_type}'
    
    def set_approval_type(self, approval_type : str) -> None : 
        self.approval_type = approval_type

    def get_approval_type(self) -> str : 
        return self.approval_type