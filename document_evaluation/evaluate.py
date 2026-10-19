import ollama
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import time

def find_similar_UT_course(new_course, candidates) -> None : 
    print("Start Final AI Evaluation")
    start_time : float = time.time()
    response = ollama.generate(
        model="gemma3n:latest",
        prompt=f"Using the following course description {new_course}, return the most similar course from the following list {candidates}. As well, can you give me and estimated % Equivalency, I do not need to hear your reasoning.",
        options = {
            'num_ctx' : 32000
        }
    )        

    # Print data for trackig purposes
    final_time : float = time.time()
    print(f"Final Answer : {response['response']}")
    print(f"Characters in new course syllabus : {len(new_course[0])}")
    print(f"Words in syllabus : {new_course[0].count(" ")}")
    print(f"Num candidates : {len(candidates)}")
    print(f"Time to generate response : {final_time - start_time}")

def candidacy_test(corpus_path, new_doc_path) -> list[str, list] :     
    print("Start Candidacy Test\n")
    # This function uses tf-idf to analyze each course in the course descriptions file
    # This gives us a vocab list of the words most important to each course
    # Using this, and evaluating the new syllabus against the same vocab list 
    # We can come up with the most likely candidates for transferring at a 
    # Considerably lower time cost than using the ai straight away

    # This will hold each 'document' (class) represented as a string
    # This first for loop just reads in the pre processed data from the text file and separates into each class
    docs = []
    i = 0
    with open(corpus_path) as f : 
        lines = f.readlines()
        for line in lines :
            if line == "\n" : 
                docs.append(str.join("", (x for x in lines[i-3:i])))

            i += 1

    # To do the evaluation, every class is converted into a vector by 
    # giving each vocab term a unique point in multi-dimensional space
    # We create a "vectorizer" that does this evaluation and call fit_transform 
    # to convert the orignal classes to the desired vector format
    vectorizer = TfidfVectorizer()
    corpuse_tfidf = vectorizer.fit_transform(docs)

    # Now we read in the new course syllabus
    with open(new_doc_path) as f : 
        new_doc = f.readlines()
        raw_text = new_doc.copy()

    # And convert it to a vector using the same vectorizer (Same vocabulary coordinates)
    new_doc_tfidf = vectorizer.transform(new_doc)
    scores = cosine_similarity(new_doc_tfidf, corpuse_tfidf).flatten()

    # Now we set a minimum threshold for similarity
    # This threshold is purposefully very low, as even very similar courses will
    # Have a low score due to noise from stop words
    threshold = max(scores) * .75
    candidates = []

    # Here we loop through the similarity score we calculated 
    # for each class compared to the new class.
    # If it reaches the threshold, we add it to the candidates
    # List to be evaluated by the AI for final equivalency
    i = 0
    for score in scores : 
        if score > threshold : 
            candidates.append(docs[i])

        i += 1

    # Print out each of our candidates for readability sake
    print("Candidates : ")
    for c in candidates : print(c)

    print("Finish Candidacy Test")

    return [raw_text, candidates]


def __main__() -> None : 
    
    directory_path = "document_evaluation/files/courses.txt"
    new_doc_path = "document_evaluation/files/test_syllabi/env_science.txt"

    data : list = candidacy_test(directory_path, new_doc_path)
    raw_text, candidates = data[0], data[1]
    
    find_similar_UT_course(raw_text,candidates)

# Preliminary Testing
# 16 seconds to do initial candidacy test
# 60 additional seconds for ai to come up with final answer
#-----------------------
# REAL WORLD TEST DATA 
# The amount of time needed for the AI evaluation is heavily dependent on the number of candidates and length of the new syllabus
# Ollama retains info from prior queries until it is restarted, and thus gets slightly faster every time an evaluation is called (As long as the new class query is similar to prior classes evaluated)

# Gemma 4 Test Data 
# Psychology test syllabus : 784 characters, 118 words, 7 candidates approx 7 minutes to evaluate
# Calculus test syllabus : 457 characters, 55 words, 1 candidates, 233 Seconds
# AI test syllabus : 503 characters, 52 words, 2 candidates, 154 seconds
# Linear Algebra test syllabus : 1272 characters, 184 words, 2 candidates, 133 seconds
# Environmental Science : 1096 characters, 170 words, 5 candidates, 125 seconds

# Gemma 3n Test Data 
# Psychology : 0.81 Seconds 85%
# Calculus : 0.69 Seconds 85%
# Ai : .81 Seconds 75% Equiv
# Linear Algebra : 0.92 Seconds 85% Equiv
# Environmental Science : 9.4 Seconds 85% equiv
#-----------------------
# By skipping the initial candidacy test and going straight to ai comparison,
# The process instead was terminated after an hour with no final answer

__main__()