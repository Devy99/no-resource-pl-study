FROM julia:1.6.7-bullseye

# Install necessary packages
RUN julia -e 'import Pkg; Pkg.add.(["Combinatorics", "Primes", "SpecialFunctions", "Dictionaries", "DataStructures", "OrderedCollections"])'

