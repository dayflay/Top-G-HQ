import pypdf
import course
import transfer_course
import sys 
sys.path.insert(0, "./document_evaluation")
import evaluate

def extrapolate_data (transfer_form : str, show_details : bool) -> dict : 
    if show_details :
        print("Grabbing student data")

    student_info : dict = {
        "student_name" : "",
        "student_id" : None,
        "student_transfer_courses" : [],
        "student_equivalent_courses" : []
    }

    # Open pdf file
    reader : pypdf.PdfReader = pypdf.PdfReader(transfer_form)

    # Ensure correct pdf was uploaded by checking number of pages
    # Crude but works for now
    if len(reader.pages) != 2 : 
        raise Exception("PDF file not of expected length")

    # Make array of text separated by newlines
    page_text_fields = reader.get_fields() 


    # Get rid of fields that are not filled out to clean up data
    # 2 loops due to not being able to edit dict while looping through it
    
    # Find blank keys
    keys_to_del : list = []
    for k in page_text_fields.keys() : 
        if not page_text_fields[k].__contains__("/V") : 
            keys_to_del.append(k)

    # Delete blank keys
    for key in keys_to_del :
        page_text_fields.__delitem__(key)

    # Add student's name and ID to student info dict
    student_info["student_name"] = page_text_fields["Student Name"]['/V']
    student_info['student_id'] = page_text_fields["UTampa ID (University of Tampa Identification) Number"]["/V"]

    # Loop through class data
    # Form holds between 0 and 6 classes at most
    for i in range(1,7) : 
        try : 
            # Grab transfer course info from attributes
            transfer_course_name = page_text_fields[f'Course Title ({i})']["/V"].strip()
            transfer_course_id : str = page_text_fields[f'Course Number ({i})']["/V"].strip()
            transfer_course_credit_hours = page_text_fields[f'Credit Hours ({i})']["/V"].strip()

            # Create new course object from data and add to the student's transfer courses
            new_transfer_course : transfer_course.transfer_course = transfer_course.transfer_course(transfer_course_name, transfer_course_id, int(transfer_course_credit_hours), "None")
            student_info["student_transfer_courses"].append(new_transfer_course)

            if show_details : 
                print(f'Added Transfer Course {i}')

        except Exception as e : 
            # If we couldn't find the class
            # Typically because a line is blank
            if show_details : 
                print(f'No Transfer Course Attribute {e}')

            # If there is no transfer course we can guarantee there is no Equivalent course either, so skip to next transfer course
            continue 

        try : 
            # Grab UT Course info
            UT_course_name = page_text_fields[f'UTampa Course Title ({i})']["/V"].strip()
            UT_course_id : str = page_text_fields[f'UTampa Course Number ({i})']["/V"].strip()

            # edit the transfer course's approval type to the one found in the equivalent course
            approval_type : str = page_text_fields[f'Approval Type ({i})']["/V"].strip()
            student_info["student_transfer_courses"][i - 1].set_approval_type(approval_type)

            # Create new UT Equivalency and add to the student's equivalent courses
            new_ut_course : course.course = course.course(UT_course_name, UT_course_id, 4)
            student_info["student_equivalent_courses"].append(new_ut_course)

            if show_details : 
                print(f"Added UT course {i}")

        except Exception as e : 
            # If we can't find it 
            # Typically because a line is blank
            if show_details : 
                print(f'No UT course attribute {e}')
            continue

    if show_details :
        print("Complete")
        
    return student_info

def extrapolate(transient_form_path = 'Data Extrapolation/files/other/test_transient_form.pdf', show_details = False) : 
    """Takes in transient pdf form and extracts student and class data"""
    # Test form that is partially filled out to test extrapolator
    data = extrapolate_data(transient_form_path, show_details)

    # Printing extrapolated data
    if show_details : 
        print()
        for key in data.keys() : 
            print(f'{key} : {data[key]}')

        print()

    # If all courses had a submitted equivalency
    if len(data['student_transfer_courses']) == len(data['student_equivalent_courses']) : 
        print(f'Send data straight to chair for approval')
        return None
        # We should probably confirm the submitted equivalencies are valid before sending for approval

    # If some courses had a submitted equivalency
    elif len(data["student_equivalent_courses"]) != 0 : 
        difference : int = len(data['student_equivalent_courses']) - len(data['student_transfer_courses'])
        print(f'Get syllabi and search for equivalencies for course(s) {data['student_transfer_courses'][difference::]}')

        # Return courses that need syllabi
        return data["student_transfer_courses"][difference::]

    # If no courses had a submitted equivalency
    else : 
        # Return all courses to get syllabi
        print(f'Get syllabi and search for equivalencies for all transfer courses')
        return data["student_transfer_courses"]


if __name__ == "__main__" : 
    extrapolate()