import os
import random
import re
import sys

DAMPING = 0.85
SAMPLES = 10000


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")
    corpus = crawl(sys.argv[1])
    ranks = sample_pagerank(corpus, DAMPING, SAMPLES)
    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")
    ranks = iterate_pagerank(corpus, DAMPING)
    print(f"PageRank Results from Iteration")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")


def crawl(directory):
    """
    Parse a directory of HTML pages and check for links to other pages.
    Return a dictionary where each key is a page, and values are
    a list of all other pages in the corpus that are linked to by the page.
    """
    pages = dict()

    # Extract all links from HTML files
    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue
        with open(os.path.join(directory, filename)) as f:
            contents = f.read()
            links = re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents)
            pages[filename] = set(links) - {filename}

    # Only include links to other pages in the corpus
    for filename in pages:
        pages[filename] = set(
            link for link in pages[filename]
            if link in pages
        )

    return pages


def transition_model(corpus, page, damping_factor):
    """
    Return a probability distribution over which page to visit next,
    given a current page.

    With probability `damping_factor`, choose a link at random
    linked to by `page`. With probability `1 - damping_factor`, choose
    a link at random chosen from all pages in the corpus.
    """
    if len(corpus[page]) == 0:
        return {p: 1 / len(corpus) for p in corpus}

    dict={k:(1-damping_factor)/len(corpus) for k in corpus.keys()}
    for p in corpus[page]:
        dict[p]+=damping_factor/len(corpus[page])
    return dict


def sample_pagerank(corpus, damping_factor, n):
    """
    Return PageRank values for each page by sampling `n` pages
    according to transition model, starting with a page at random.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    PR={k:0 for k in corpus.keys()}
    page=random.choice(list(corpus.keys()))
    for i in range(n):
        PR[page]+=1
        page=random.choices(list(transition_model(corpus,page,damping_factor).keys()),list(transition_model(corpus,page,damping_factor).values()),k=1)[0]
    return {k:PR[k]/n for k in PR.keys()}


def iterate_pagerank(corpus, damping_factor):
    """
    Return PageRank values for each page by iteratively updating
    PageRank values until convergence.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    PR={k:1/len(corpus) for k in corpus.keys()}
    N=len(PR)
    t=True
    while t:
        t=False
        new_PR={k:(1-damping_factor)/N for k in PR.keys()}
        for page, p in PR.items():
            if len(corpus[page])==0:
                for k in new_PR.keys():
                    new_PR[k]+=damping_factor*p/N
            for i in corpus[page]:
                new_PR[i]+=damping_factor*p/len(corpus[page])
        for k in PR.keys():
            if abs(PR[k]-new_PR[k])>0.001:
                t=True
                break
        PR=new_PR
        # print(PR)
    
    return PR
    

# print(transition_model({"1.html": {"2.html", "3.html"}, "2.html": {"3.html"}, "3.html": {"2.html"}},"1.html",0.85))
# print(iterate_pagerank({'1': {'2'}, '2': {'1', '3'}, '3': {'2', '4'}, '4': {'2'}},0.85))
if __name__ == "__main__":
    main()

