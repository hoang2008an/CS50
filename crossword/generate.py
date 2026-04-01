import sys
from typing import Any
from crossword import *


class CrosswordCreator():

    def __init__(self, crossword):
        """
        Create new CSP crossword generate.
        """
        self.crossword = crossword
        self.domains = {
            var: self.crossword.words.copy()
            for var in self.crossword.variables
        }

    def letter_grid(self, assignment):
        """
        Return 2D array representing a given assignment.
        """
        letters = [
            [None for _ in range(self.crossword.width)]
            for _ in range(self.crossword.height)
        ]
        for variable, word in assignment.items():
            direction = variable.direction
            for k in range(len(word)):
                i = variable.i + (k if direction == Variable.DOWN else 0)
                j = variable.j + (k if direction == Variable.ACROSS else 0)
                letters[i][j] = word[k]
        return letters

    def print(self, assignment):
        """
        Print crossword assignment to the terminal.
        """
        letters = self.letter_grid(assignment)
        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                if self.crossword.structure[i][j]:
                    print(letters[i][j] or " ", end="")
                else:
                    print("█", end="")
            print()

    def save(self, assignment, filename):
        """
        Save crossword assignment to an image file.
        """
        from PIL import Image, ImageDraw, ImageFont
        cell_size = 100
        cell_border = 2
        interior_size = cell_size - 2 * cell_border
        letters = self.letter_grid(assignment)

        # Create a blank canvas
        img = Image.new(
            "RGBA",
            (self.crossword.width * cell_size,
             self.crossword.height * cell_size),
            "black"
        )
        font = ImageFont.truetype("assets/fonts/OpenSans-Regular.ttf", 80)
        draw = ImageDraw.Draw(img)

        for i in range(self.crossword.height):
            for j in range(self.crossword.width):

                rect = [
                    (j * cell_size + cell_border,
                     i * cell_size + cell_border),
                    ((j + 1) * cell_size - cell_border,
                     (i + 1) * cell_size - cell_border)
                ]
                if self.crossword.structure[i][j]:
                    draw.rectangle(rect, fill="white")
                    if letters[i][j]:
                        _, _, w, h = draw.textbbox((0, 0), letters[i][j], font=font)
                        draw.text(
                            (rect[0][0] + ((interior_size - w) / 2),
                             rect[0][1] + ((interior_size - h) / 2) - 10),
                            letters[i][j], fill="black", font=font
                        )

        img.save(filename)

    def solve(self):
        """
        Enforce node and arc consistency, and then solve the CSP.
        """
        self.enforce_node_consistency()
        self.ac3()
        return self.backtrack(dict())

    def enforce_node_consistency(self):
        """
        Update `self.domains` such that each variable is node-consistent.
        (Remove any values that are inconsistent with a variable's unary
         constraints; in this case, the length of the word.)
        """
        self.domains={key:set([var for var in self.domains[key] if len(var)==key.length]) for key in self.domains.keys()}
    def check_consistence(self,x ,y ,word):
        if self.crossword.overlaps[x,y] is None:
            return True
        i,j=self.crossword.overlaps[x,y]

        for w in self.domains[y]:
            if w[j]==word[i]:
                return True
            
        return False
    def revise(self, x, y):
        """
        Make variable `x` arc consistent with variable `y`.
        To do so, remove values from `self.domains[x]` for which there is no
        possible corresponding value for `y` in `self.domains[y]`.

        Return True if a revision was made to the domain of `x`; return
        False if no revision was made.
        """
        if x == y:
            return False
        if self.crossword.overlaps[x,y] is None:
            return False
        remove_word=set()
        for word in self.domains[x]:
            if not self.check_consistence(x,y,word):
                remove_word.add(word)
        self.domains[x]-=remove_word
        return True if len(remove_word)>0 else False


    def ac3(self, arcs=None):
        """
        Update `self.domains` such that each variable is arc consistent.
        If `arcs` is None, begin with initial list of all arcs in the problem.
        Otherwise, use `arcs` as the initial list of arcs to make consistent.

        Return True if arc consistency is enforced and no domains are empty;
        return False if one or more domains end up empty.
        """
        queue=set()
        if arcs is not None:
            queue=set(arcs)
        else:
            queue=set([
                (i,j) for i in self.crossword.variables for j in self.crossword.variables if i != j and self.crossword.overlaps[i,j] !=None
            ])
        while queue:
            x,y =queue.pop()
            if self.revise(x,y):
                if not self.domains[x]:
                    return False
                else:
                    for z in self.crossword.neighbors(x):
                        if z==y:
                            continue
                        else:
                            queue.add((z,x))
        return True


    def assignment_complete(self, assignment):
        """
        Return True if `assignment` is complete (i.e., assigns a value to each
        crossword variable); return False otherwise.
        """
        for var in self.crossword.variables:
            if var not in assignment or assignment[var] is None:
                return False
        return True

    def consistent(self, assignment):
        """
        Return True if `assignment` is consistent (i.e., words fit in crossword
        puzzle without conflicting characters); return False otherwise.
        """
        words=set()
        for var,word in assignment.items():
            if var.length != len(word):
                return False
            if word in words:
                return False
            for var2 in assignment.keys():
                if var==var2 or assignment[var2] is None or self.crossword.overlaps[var,var2] is None:
                    continue
                i,j =self.crossword.overlaps[var,var2]
                if word[i]!=assignment[var2][j]:
                    return False
            words.add(word)
        return True

    def order_domain_values(self, var, assignment):
        """
        Return a list of values in the domain of `var`, in order by
        the number of values they rule out for neighboring variables.
        The first value in the list, for example, should be the one
        that rules out the fewest values among the neighbors of `var`.
        """
        # mvp
        ruled_out={k:0 for k in self.domains[var]}
        for neighbor in self.crossword.neighbors(var):
            if neighbor in assignment:
                continue
            i,j=self.crossword.overlaps[var,neighbor]
            for word in self.domains[var]:
                for w in self.domains[neighbor]:
                    if word[i]!=w[j]:
                        ruled_out[word]+=1
        return sorted(self.domains[var], key=lambda x: ruled_out[x])


    def select_unassigned_variable(self, assignment):
        """
        Return an unassigned variable not already part of `assignment`.
        Choose the variable with the minimum number of remaining values
        in its domain. If there is a tie, choose the variable with the highest
        degree. If there is a tie, any of the tied variables are acceptable
        return values.
        """
        unassigned = [v for v in self.crossword.variables if v not in assignment]
        if not unassigned:
            return None

        # MRV: smallest domain
        min_domain = min(len(self.domains[v]) for v in unassigned)
        candidates = [v for v in unassigned if len(self.domains[v]) == min_domain]

        # Degree tie-break: most neighbors
        return max(candidates, key=lambda v: len(self.crossword.neighbors(v)))

    def backtrack(self, assignment):
        """
        Using Backtracking Search, take as input a partial assignment for the
        crossword and return a complete assignment if possible to do so.

        `assignment` is a mapping from variables (keys) to words (values).

        If no assignment is possible, return None.
        """
        if not self.consistent(assignment):
            return None
        var=self.select_unassigned_variable(assignment)
        if not var:
                return assignment
        for word in self.order_domain_values(var,assignment):
            assignment[var]=word
            a=self.backtrack(assignment)
            if a is not None:
                return assignment
        if var in assignment: 
            del assignment[var]
        return None



def main():

    # Check usage
    if len(sys.argv) not in [3, 4]:
        sys.exit("Usage: python generate.py structure words [output]")

    # Parse command-line arguments
    structure = sys.argv[1]
    words = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) == 4 else None

    # Generate crossword
    crossword = Crossword(structure, words)
    creator = CrosswordCreator(crossword)
    assignment = creator.solve()

    # Print result
    if assignment is None:
        print("No solution.")
    else:
        creator.print(assignment)
        if output:
            creator.save(assignment, output)


if __name__ == "__main__":
    main()
