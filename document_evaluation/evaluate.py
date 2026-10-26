import ollama
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import time

def find_similar_UT_course(new_course, candidates, display_stats = False) -> list[str, int] : 
    print("Start Final AI Evaluation")
    start_time : float = time.time()
    response = ollama.generate(
        model="gemma3n:latest",
        prompt=f"Using the following course description {new_course}, return the most similar course from the following list {candidates}. As well, can you give me and estimated % Equivalency down to the tenth of a percent, I do not need to hear your reasoning. Format as : Course Title : Equivalency %",
        options = {
            'num_ctx' : 32000
        }
    )        

    # Print data for trackig purposes
    final_time : float = time.time()

    if display_stats : 
        print(f"Characters in new course syllabus : {len(new_course[0])}")
        print(f"Words in syllabus : {new_course[0].count(" ")}")
        print(f"Num candidates : {len(candidates)}")
        print(f"Time to generate response : {final_time - start_time}")

    vals : list = response['response'].split(':')
    return [vals[0].strip(), float(vals[1].strip()[0:-1])]

def candidacy_test(corpus_path, new_doc_path, display_candidates = False) -> list[str, list] :     
    print("Start Candidacy Test")
    # This function uses tf-idf 
    # This gives us a vocab list of the words most important to each course
    # Using this, and evaluating the new syllabus against the same vocab list 
    # We can come up with the most likely candidates for transferring at a 
    # Considerably lower time cost and space cost than using the ai straight away

    # This will hold each 'document' (class) represented as a string
    docs : list[str] = []
    i : int = 0

    # Read in data
    with open(corpus_path) as f : 
        lines = f.readlines()
        for line in lines :
            if line == "\n" : 
                docs.append(str.join("", (x for x in lines[i-3:i])))

            i += 1

    # To do the evaluation, every class is converted into a vector by 
    # giving each vocab term a unique point in multi-dimensional space
    vectorizer = TfidfVectorizer()
    corpuse_tfidf = vectorizer.fit_transform(docs)

    # Read in new course syllabus
    with open(new_doc_path) as f : 
        new_doc : list[str] = f.readlines()
        raw_text : list[str] = new_doc.copy()

    # Vectorize using the same vectorizer (Same vocabulary coordinates)
    new_doc_tfidf = vectorizer.transform(new_doc)

    # Calculate similarity scores
    scores = cosine_similarity(new_doc_tfidf, corpuse_tfidf).flatten()

    # Now we set a minimum threshold for similarity This threshold is purposefully very low, as even very similar courses will Have a low score due to noise from stop words
    threshold : float = max(scores) * .75
    candidates : list[str] = []

    # Get most likely candidates
    i : int = 0
    for score in scores : 
        if score > threshold : 
            candidates.append(docs[i])

        i += 1

    # Print out each of our candidates for readability sake
    if display_candidates : 
        print("Candidates : ")
        for c in candidates : print(c)

    print("Finish Candidacy Test")

    return [raw_text, candidates]


def evaluate(new_syllabus_path : str, max_attempts : int = 3) -> list[str, int] : 
    
    UT_courses_path : str = "document_evaluation/files/courses.txt"
    new_doc_path : str = new_syllabus_path

    data : list = candidacy_test(UT_courses_path, new_doc_path)
    raw_text, candidates = data[0], data[1]

    attempts = 0
    success : bool = False

    # Retry several times in case of random connection errors in ollama
    while attempts < max_attempts : 
        try : 
            equiv_course, equiv_percent = find_similar_UT_course(raw_text,candidates)
            success = True 

        except Exception as e : 
            print(f'Error : {e}')

            if attempts < max_attempts - 1 : 
                print(f'Attempting request again...')
            else : 
                print(f'Reached max attempts, try again later')

            attempts += 1
        
        if success : 
            print(f'{equiv_course}, {equiv_percent}%')
            return [equiv_course, equiv_percent]

    return -1

evaluate("document_evaluation/files/test_syllabi/env_science.txt")