import sys
import copy
from copy import deepcopy
import PySimpleGUI as sg
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import time
import math
import matplotlib
import random

"""
=====================================================================================================================
                                            Hamed Musleh , id =1221036
*********************************************************************************************************************
                                           Mohammad Ewais , id = 1220053
=====================================================================================================================
"""
matplotlib.rcParams['font.family'] = 'Segoe UI Emoji'

# from pyparsing import countedArray
undeliverable_packages = []
Vehicles = {}
Packages = {}
Vehicles_copy = copy.deepcopy(Vehicles)
Packages_copy = copy.deepcopy(Packages)


####################################################################################################################
###############################                 RANDOM STATE SELECTION          ####################################
####################################################################################################################
def Random_State(current_state):
    next_state = {}
    x = random.randint(0, 2)

    if x == 0:
        next_state = Swap_Package_in_Same_Car(current_state)
    elif x == 1:
        next_state = Swap_Package_Between_Cars(current_state)
    else:
        next_state = Move_Package_in_Diff_Cars(current_state)

    return next_state


######################################################################################################################
###############################                 SWAPS FUNCTIONS          ##############################################
######################################################################################################################
def Check_And_Rebalance(current_state):
    total_packages = sum(len(packages) - 1 for packages in current_state.values())
    if total_packages == 0:
        return current_state

    for vehicle, packages in current_state.items():
        count = len(packages) - 1
        ratio = count / total_packages

        if ratio >= 0.8 and not are_packages_too_close(packages):
            print(f"Vehicle {vehicle} contains {ratio * 100:.2f}% of packages. Rebalancing...")
            return From_Fall_to_Empty(current_state)

    return current_state


def are_packages_too_close(packages, min_avg_distance=15):
    # Extract coordinates of the packages (excluding the starting point at index 0)
    coords = [pkg[0] for pkg in packages[1:]]
    if len(coords) < 2:
        return False  # Not enough packages to compare distances

    total_distance = 0
    count = 0

    # Calculate the pairwise distances between all package coordinates
    for i in range(len(coords)):
        for j in range(i + 1, len(coords)):
            x1, y1 = coords[i]
            x2, y2 = coords[j]
            distance = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
            total_distance += distance
            count += 1

    # Compute the average distance
    avg_distance = total_distance / count if count > 0 else 0

    # Return True if the average distance is less than the minimum allowed
    return avg_distance < min_avg_distance


def Swap_Package_in_Same_Car(current_state):
    next_state = {}
    fake_current = copy.deepcopy(current_state)
    random_vehicle_key = random.choice(list(fake_current.keys()))
    print("Random car is:", len(fake_current[random_vehicle_key]), fake_current[random_vehicle_key])
    max = 100 * len(Vehicles)
    i = 0
    while i < max:
        i += 1
        if len(fake_current[random_vehicle_key]) > 2:

            x = random.randint(1, len(fake_current[random_vehicle_key]) - 1)
            y = random.randint(1, len(fake_current[random_vehicle_key]) - 1)

            while y == x:
                y = random.randint(1, len(fake_current[random_vehicle_key]) - 1)

            print(
                f"Swapping package {x}: {fake_current[random_vehicle_key][x]} with package {y}: {fake_current[random_vehicle_key][y]}")

            fake_current[random_vehicle_key][x], fake_current[random_vehicle_key][y] = fake_current[random_vehicle_key][
                y], fake_current[random_vehicle_key][x]

            print("After swap:", fake_current[random_vehicle_key])
            print("current_state : ", current_state)

            next_state = fake_current
            print("next state : ", next_state)
            next_state = Check_And_Rebalance(next_state)
            return next_state
        else:
            fake_current = copy.deepcopy(current_state)
            random_vehicle_key = random.choice(list(fake_current.keys()))  # سيارة عشوائية
            continue
    next_state = current_state

    return next_state


def Swap_Package_Between_Cars(current_state):
    Vehicles_copy = deepcopy(Vehicles)
    if current_state is None:
        raise ValueError("current_state is None in Swap_Package_Between_Cars")

    next_state = {}
    fake_current = copy.deepcopy(current_state)
    Vehicles_copy = {k.strip(): v for k, v in Vehicles_copy.items()}
    max_iter = 70 * len(Vehicles_copy)
    i = 0
    success = False

    while i < max_iter:
        i += 1
        car1_key = random.choice(list(fake_current.keys()))
        if len(fake_current.get(car1_key, [])) <= 1:
            continue

        remaining_keys = [k for k in fake_current.keys() if k != car1_key and len(fake_current[k]) > 1]
        if not remaining_keys:
            continue
        car2_key = random.choice(remaining_keys)

        car1_key = car1_key.strip()
        car2_key = car2_key.strip()

        if car1_key not in Vehicles_copy or car2_key not in Vehicles_copy:
            continue

        x = fake_current[car1_key][:]
        y = fake_current[car2_key][:]

        total_weight_car1 = sum(pkg[1] for pkg in x)
        total_weight_car2 = sum(pkg[1] for pkg in y)

        random_Pack_from_x = random.randint(1, len(x) - 1)
        random_Pack_from_y = random.randint(1, len(y) - 1)

        package_x_weight = x[random_Pack_from_x][1]
        package_y_weight = y[random_Pack_from_y][1]

        removed_package_from_x = x.pop(random_Pack_from_x)
        removed_package_from_y = y.pop(random_Pack_from_y)

        new_weight_car1 = (total_weight_car1 - package_x_weight) + package_y_weight
        new_weight_car2 = (total_weight_car2 - package_y_weight) + package_x_weight

        if new_weight_car1 < Vehicles_copy[car1_key] and new_weight_car2 < Vehicles_copy[car2_key]:
            x.insert(random.randint(1, len(x)), removed_package_from_y)
            y.insert(random.randint(1, len(y)), removed_package_from_x)

            next_state[car1_key] = x
            next_state[car2_key] = y
            print(next_state)
            success = True
            break

    merged_state = copy.deepcopy(current_state)
    merged_state.update(next_state)

    sorted_keys = sorted(merged_state.keys(), key=lambda k: int(k.lstrip('v')))
    sorted_merged_state = {k: merged_state[k] for k in sorted_keys}

    print("Next state:", sorted_merged_state)
    next_state = Check_And_Rebalance(next_state)

    return sorted_merged_state


def Move_Package_in_Diff_Cars(current_state):
    next_state = {}
    Vehicles_copy = deepcopy(Vehicles)
    fake_current = copy.deepcopy(current_state)
    max_it = 40 * len(Vehicles)
    i = 0
    while i < max_it:
        i += 1

        random_car = random.choice(list(fake_current.keys()))
        random_car = random_car.strip()

        packages = fake_current[random_car]

        total_weight = sum(package[1] for package in packages[1:])

        save_random_car = fake_current.pop(random_car)

        remaining_cars = list(fake_current.keys())
        if not remaining_cars:
            print("No remaining cars to select a package from.")
            return current_state

        random_car_for_package = random.choice(remaining_cars)
        car_packages = fake_current[random_car_for_package]

        if len(car_packages) > 1:
            random_package = random.choice(car_packages[1:])

        else:
            fake_current = copy.deepcopy(current_state)
            continue
        print("Selected package:", random_package)
        print("From car:", random_car_for_package)

        print("hamed : ", Vehicles_copy)
        print("dddddd")
        if Vehicles_copy[random_car_for_package] > total_weight + random_package[1]:
            print("The package can be moved to the selected car.")

            removed_package = car_packages.pop(car_packages.index(random_package))
            save_random_car.insert(random.randint(1, len(save_random_car)), removed_package)
            print("majd : ", save_random_car)
            fake_current[random_car] = save_random_car

            print("Updated car with the new package:", random_car)
            print("current state : ", current_state)
            print("final result : ", fake_current)

            sorted_items = sorted(fake_current.items(), key=lambda x: int(x[0][1:]))

            fake_current = dict(sorted_items)

            next_state = fake_current
            print("initial : ", current_state)
            print("final : ", next_state)
            next_state = Check_And_Rebalance(next_state)
            return next_state
        else:
            fake_current = copy.deepcopy(current_state)
            print("Not enough capacity in the selected car for the package.")
    next_state = current_state
    return next_state


def From_Fall_to_Empty(current_state):
    if not current_state:
        return current_state

    # Create a deep copy of the current state to avoid modifying the original
    new_state = copy.deepcopy(current_state)

    # Sort vehicles by the number of packages (excluding the starting point at index 0), descending
    sorted_vehicles = sorted(new_state.items(), key=lambda item: len(item[1]) - 1, reverse=True)

    # Get the most loaded vehicle
    most_loaded_car, most_loaded_packages = sorted_vehicles[0]
    packages_to_move = most_loaded_packages[1:]  # Exclude the starting point (0,0,0,0)

    # Determine how many packages to move (50% of total)
    half_count = len(packages_to_move) // 2
    if half_count == 0:
        return current_state  # Nothing to move

    packages_selected = packages_to_move[:half_count]

    # Remove selected packages from the original vehicle
    new_state[most_loaded_car] = [most_loaded_packages[0]] + packages_to_move[half_count:]

    # Select the two least loaded vehicles
    least_loaded_vehicles = sorted_vehicles[-2:]

    # Distribute selected packages evenly between the two least loaded vehicles
    index = 0
    for pkg in packages_selected:
        car_name = least_loaded_vehicles[index % len(least_loaded_vehicles)][0]
        new_state[car_name].append(pkg)
        index += 1

    # Sort the dictionary by vehicle number (optional)
    sorted_keys = sorted(new_state.keys(), key=lambda k: int(k.lstrip('v')))
    final_state = {k: new_state[k] for k in sorted_keys}

    print(current_state)
    print(final_state)
    return final_state


#######################################################################################################################
#####################################               Initial State       ###############################################
#######################################################################################################################
def initial_state(v, p):
    """
    Generate a valid initial state by distributing packages to vehicles.
    - Ensures no undeliverable (overcapacity) packages exist.
    - Guarantees each vehicle gets at least one package if possible.
    - Retries until successful distribution.
    Returns: dict mapping vehicle to a list of assigned packages.
    """
    i = 0
    max_itr = 1000
    while i < max_itr:
        i += 1
        Vehicles_copy = copy.deepcopy(v)
        Packages_copy = copy.deepcopy(p)
        initial_dict = {vehicle: [(0, 0, 0, 0)] for vehicle in Vehicles_copy.keys()}
        undeliverable_packages = []

        # Step 1: Remove undeliverable packages (too heavy for any vehicle)
        for pkg_id, pkg_data in list(Packages_copy.items()):
            weight = pkg_data[1]
            if all(weight > cap for cap in Vehicles_copy.values()):
                undeliverable_packages.append((pkg_id, weight))
                del Packages_copy[pkg_id]

        # Step 2: Exit if there's any truly undeliverable package
        if undeliverable_packages:
            print("Program stopped: Undeliverable Packages (Overcapacity):")
            for pid, w in undeliverable_packages:
                print(f"  • Package {pid} - Weight: {w} kg")
            return None  # Exit if packages are undeliverable.

        # Step 3: Try to assign at least one package to each vehicle
        pkg_ids = list(Packages_copy.keys())
        random.shuffle(pkg_ids)
        vehicles = list(Vehicles_copy.keys())
        failed = False

        for vehicle in vehicles:
            if not pkg_ids:
                break  # no more packages
            pkg_id = pkg_ids.pop(0)
            coords, weight, priority = Packages_copy[pkg_id]

            if weight <= Vehicles_copy[vehicle]:
                initial_dict[vehicle].append((coords, weight, priority))
                Vehicles_copy[vehicle] -= weight
                del Packages_copy[pkg_id]
            else:
                # Try to find another package that fits this vehicle
                found = False
                for alt_id in pkg_ids:
                    alt_coords, alt_weight, alt_priority = Packages_copy[alt_id]
                    if alt_weight <= Vehicles_copy[vehicle]:
                        initial_dict[vehicle].append((alt_coords, alt_weight, alt_priority))
                        Vehicles_copy[vehicle] -= alt_weight
                        pkg_ids.remove(alt_id)
                        del Packages_copy[alt_id]
                        found = True
                        break
                if not found:
                    failed = True
                    break

        if failed:
            continue  # restart from scratch

        # Step 4: Distribute remaining packages randomly
        random.shuffle(pkg_ids)
        for pkg_id in pkg_ids:
            coords, weight, priority = Packages_copy[pkg_id]
            assigned = False

            for _ in range(len(vehicles)):
                veh = random.choice(vehicles)
                if weight <= Vehicles_copy[veh]:
                    initial_dict[veh].append((coords, weight, priority))
                    Vehicles_copy[veh] -= weight
                    assigned = True
                    break

            if not assigned:
                for veh in vehicles:
                    if weight <= Vehicles_copy[veh]:
                        initial_dict[veh].append((coords, weight, priority))
                        Vehicles_copy[veh] -= weight
                        assigned = True
                        break

            if not assigned:
                print(f"Package {pkg_id} could not be assigned (unexpected).")
                failed = True
                break

        if not failed:
            return initial_dict

    return None  # Return None if no successful assignment is found within max_itr.


#######################################################################################################################
######################################          Objective Function        #############################################
#######################################################################################################################
# calculate the distance + Objective Function  for each state
def Distance(state):
    import math
    alpha = 0.5
    total_score = 0

    for vehicle, packages in state.items():
        x, y = 0, 0

        for pkg in packages[1:]:
            new_x, new_y = pkg[0]
            priority = pkg[2]
            distance = math.sqrt((new_x - x) ** 2 + (new_y - y) ** 2)

            if priority <= 0:
                print("Error: Priority must be > 0")
                exit(0)

            if distance < 40:

                weighted = distance * (1 + alpha * (1 / priority))
            else:

                weighted = distance

            total_score += weighted
            x, y = new_x, new_y

        if len(packages) > 1:
            back_to_start = math.sqrt(x ** 2 + y ** 2)
            total_score += back_to_start

    return total_score


#######################################################################################################################
#######################################################################################################################
#######################################################################################################################
###############################             Simulated_Annealing         ###############################################
#######################################################################################################################
#######################################################################################################################
#######################################################################################################################
def simulated_annealing(current_state, cooling_rate):
    Temperature = 1000.0
    max_iters = 100
    temp_threshold = 1.0
    for i in range(max_iters):
        if Temperature <= temp_threshold:
            break
        Temperature *= cooling_rate

        next_state = Random_State(current_state)
        print(current_state)
        print(next_state)
        delta = Distance(current_state) - Distance(next_state)

        if delta > 0:
            current_state = next_state
            Temperature *= cooling_rate
        else:
            probability = math.exp(delta / Temperature)
            if random.random() < probability:
                current_state = next_state

    return current_state


############################################################################################################
#############################################################################################################
#############################################################################################################
def check_total_capacity_vs_packages(vehicles_data, packages_data, tolerance_percent=5):
    total_vehicle_capacity = sum(vehicles_data.values())
    total_packages_weight = sum(pkg[1] for pkg in packages_data.values())

    allowed_weight = total_vehicle_capacity * (1 + tolerance_percent / 100)

    print(f"Total Vehicle Capacity: {total_vehicle_capacity} kg")
    print(f"Total Packages Weight: {total_packages_weight} kg")

    if total_packages_weight > allowed_weight:
        print(
            f"Program stopped: Total package weight exceeds total vehicle capacity by more than {tolerance_percent}%")
        print("This means assignment is most likely impossible.")
        exit()


#######################################################################################################################
###############################             Genetic_Algorithm           ###############################################
#######################################################################################################################
'''
1) Generate a population of x (100) random states (states/Chromosomes)==(POPULATION)
2) Evaluate the fitness of each state in the population (Objective Function)    
3) Select the fittest k (50) states/chromosomes to get the next generation (Best chromosomes from Objective Function standpoint)
4) Pair the Best k (50) chromosomes and pair them together into k/2 (25) parent chromosomes for part 5
5) Crossover and mutation operations to generate another k (50) number of new states (new generation/population)
6) Repeat steps 2-4 until a stopping criterion is met

'''


def Generate_Initial_Population(InitialSize, MaxAttempts=1000):  # Generate the initial population of x chromosomes

    InitialPopulation = []  # Contains InitialSize chromosomes
    AddedChromosomes = set()  # Contains all Chromosome values already inside InitialPopulation
    Attempts = 0  # avoiding run time error

    while len(InitialPopulation) < InitialSize and Attempts < MaxAttempts:  # loop InitialSize number of times

        Attempts += 1
        Chromosome = initial_state(Vehicles, Packages)  # get a random state
        if Chromosome is None :
            continue
        TotalPackages = sum(len(v) - 1 for v in Chromosome.values())  # gets number of packages in new chromosome

        if TotalPackages != len(Packages):  # number of packages in new chromosome vs Actual Number of packages
            continue

        TempState = tuple((pkg[0], pkg[1], pkg[2])  # (x, y), Weight, Priority
                          for Vehicle in Chromosome.values() for pkg in Vehicle[1:])

        if TempState not in AddedChromosomes:
            AddedChromosomes.add(TempState)
            InitialPopulation.append(Chromosome)

    if Attempts >= MaxAttempts:
        print(
            f"Error: Maximum Iterations reached.\nInitial Population Generated = {len(InitialPopulation)} out of {InitialSize} with Attempts={Attempts}")
        sys.exit(1)
    if InitialPopulation is None :
        print("Can not find state\n")
        exit(1)
    return InitialPopulation


def Choose_Top_Parents(Population, NumberOfParents):  # choose best Chromosomes based on Fitness Funtion

    print(Population[0])
    FitnessFunctionDict = {Distance(state): state for state in Population}  # FitnessFunction:State
    print(FitnessFunctionDict)
    print("hamed")
    print("hahhaa")
    # ترتيب FitnessFunctionDict من الأقل إلى الأكبر حسب المسافة
    BestOfPopulation = [state for distance, state in sorted(FitnessFunctionDict.items())][:NumberOfParents]
    # طباعة أفضل الآباء
    print(f"\n---------------\n Selected Parents:")
    i = 0
    for state in BestOfPopulation:
        print(f"\nState {i}:")
        i += 1
        for vehicle, packages in state.items():
            print(f"  {vehicle}: {packages}")

    return BestOfPopulation


'''
CrossOver:
1- Take 2 parents
2- From each parent randomly select a certian number of vehicles (same number of vehicles from each parent)
So far we have:  (for example)
parent1:  v1 : [((10,20),25,3),..]
parent2:  v6 : [((33,44),12,2),..]
Now what we want to do is in a loop (certian number of times):
1-select 40% of random packages inside v1, and swap them with the packages inside v6. So is we took 2 packages from v1 we swap them with 40% of packages from v6 (like swap 2 packages with 4 is fine)
2- if the weight capacity for those 2 vehicles exceeds capacity we return to step one
3- if the weight capacity for those 2 vehicles is less than capacity those are our new children
4-if we keep repeating step one until we reach our limit we them go pack to step 2 for randomly selecting vehicles
5- If both vehicles have nothing in them or the same packages select another vehicle
'''


def Cross_Over(Parent1, Parent2, mutation_rate):
    # Initialize children
    OuterLoopTries = 100
    Child1 = {v: [(0, 0, 0, 0)] for v in Parent1.keys()}
    Child2 = {v: [(0, 0, 0, 0)] for v in Parent2.keys()}
    print(Parent1)

    cleaned_parent1 = []
    cleaned_parent2 = []

    for vehicle, packages in Parent1.items():
        real_packages = [pkg for pkg in packages if pkg != (0, 0, 0, 0)]
        if real_packages:
            cleaned_parent1.append((vehicle, real_packages))

    for vehicle, packages in Parent2.items():
        real_packages = [pkg for pkg in packages if pkg != (0, 0, 0, 0)]
        if real_packages:
            cleaned_parent2.append((vehicle, real_packages))
    print(Parent1)
    print(Parent2)
    print(cleaned_parent1)
    print(cleaned_parent2)
    # Contains Total number of packages in a state
    NumberOfTotalPackages = sum(len(v) - 1 for v in Parent1.values())

    print(f"Total Number of Packages: {NumberOfTotalPackages}")
    print(f"Whole State1: {Parent1}")
    print(f"Whole State2: {Parent2}")

    # Loop through the specified number of attempts (OuterLoopTries)
    for RandomVehicles in range(OuterLoopTries):
        vehicle_ids = list(Vehicles.keys())  # Get list of all vehicle IDs
        num_vehicles = len(vehicle_ids)  # Get the total number of vehicles

        # Choose a random number (or use a formula) to split the first vehicles from base_parent
        split_index = random.randint(1,
                                     num_vehicles - 1)  # Randomly split, or use a fixed formula (e.g., num_vehicles // 2)

        # Randomly select which parent will be the base (Parent1 or Parent2)
        base_parent = random.choice([Parent1, Parent2])
        # The other parent is the one that's not chosen as base_parent
        other_parent = Parent2 if base_parent == Parent1 else Parent1

        # Initialize empty dictionaries for Child1 and Child2
        Child1 = {}
        Child2 = {}

        # Function to filter out the empty packages (i.e., (0, 0, 0, 0)) and keep only valid ones
        def filtered_packages(pkgs):
            return [(0, 0, 0, 0)] + [pkg for pkg in pkgs if pkg != (0, 0, 0, 0)]

        # Fill Child1 in reverse (opposite of Child2)
        for i, v in enumerate(vehicle_ids):
            if i < split_index:
                Child1[v] = filtered_packages(base_parent[v])
            else:
                Child1[v] = filtered_packages(other_parent[v])

        # Fill Child2 in reverse (opposite of Child1)
        for i, v in enumerate(vehicle_ids):
            if i < split_index:
                Child2[v] = filtered_packages(other_parent[v])
            else:
                Child2[v] = filtered_packages(base_parent[v])

        # print the result
        print("Child1:")
        for k, v in Child1.items():
            print(f"{k}: {v}")

        print("\nChild2:")
        for k, v in Child2.items():
            print(f"{k}: {v}")
        print(Child1)

        # Remove duplicate packages from each child

        def remove_duplicate_packages(child):
            seen = set()
            for v in child:
                new_pkgs = [(0, 0, 0, 0)]
                for pkg in child[v]:
                    if pkg != (0, 0, 0, 0) and pkg not in seen:
                        new_pkgs.append(pkg)
                        seen.add(pkg)
                child[v] = new_pkgs

        # Apply the removal

        remove_duplicate_packages(Child1)
        remove_duplicate_packages(Child2)

        print("Child1:")
        for k, v in Child1.items():
            print(f"{k}: {v}")

        print("Child2:")
        for k, v in Child2.items():
            print(f"{k}: {v}")

        # Get all packages currently used in the child (excluding (0, 0, 0, 0))
        def get_used_packages(child):
            used = set()
            for pkgs in child.values():
                for pkg in pkgs:
                    if pkg != (0, 0, 0, 0):
                        used.add(pkg)
            return used

        # Calculate the total weight of a list of packages
        def total_weight(pkgs):
            return sum(pkg[1] for pkg in pkgs if pkg != (0, 0, 0, 0))

        # Fill missing packages into a child, ensuring vehicle capacity is not exceeded
        def fill_missing_packages(child, all_packages, Vehicles):
            used = get_used_packages(child)
            missing = [pkg for pkg in all_packages.values() if pkg not in used]

            for pkg in missing:
                inserted = False
                vehicle_ids = list(child.keys())
                random.shuffle(vehicle_ids)  # Randomize vehicle order
                for v in vehicle_ids:
                    current_weight = total_weight(child[v])
                    if current_weight + pkg[1] <= Vehicles[v]:
                        child[v].append(pkg)
                        inserted = True
                        break
                if not inserted:
                    print("Full Car !")
                    continue

        fill_missing_packages(Child1, Packages, Vehicles)
        fill_missing_packages(Child2, Packages, Vehicles)
        print(Child1)
        print(Child2)
        if i % int(1 / mutation_rate) == 0:
            x = random.randint(0, 2)
            if x == 0:
                Child1 = Swap_Package_in_Same_Car(Child1)
                Child2 = Swap_Package_in_Same_Car(Child2)
            elif x == 2:
                Child1 = Swap_Package_Between_Cars(Child1)
                Child2 = Swap_Package_Between_Cars(Child2)
            else:
                Child2 = Move_Package_in_Diff_Cars(Child2)
                Child1 = Move_Package_in_Diff_Cars(Child1)
        Child1 = Check_And_Rebalance(Child1)
        Child2 = Check_And_Rebalance(Child2)
        return Child1, Child2

        def count_packages(child):
            return sum(len([pkg for pkg in pkgs if pkg != (0, 0, 0, 0)]) for pkgs in child.values())

        # حساب عدد البكجات في Child1
        num_packages_child1 = count_packages(Child1)

    if count_packages(Child1) != count_packages(Parent1) or count_packages(Child2) != count_packages(Parent1):
        Child1 = Check_And_Rebalance(Child1)
        Child2 = Check_And_Rebalance(Child2)
        Child1, Child2 = Cross_Over(Parent1, Parent2, mutation_rate)

        return Child1, Child2


def Genetic_Algorithm(mutation_rate, population_size):
    MaxIterations = 500
    NumberOfParents = population_size // 2

    InitialPopulation = Generate_Initial_Population(population_size)
    BestParents = Choose_Top_Parents(InitialPopulation, NumberOfParents)

    ParentsANDChildren = BestParents.copy()

    Iterations = 0
    while Iterations < MaxIterations:
        NewGeneration = []
        for i in range(0, len(BestParents) - 1, 2):
            Parent1 = BestParents[i]
            Parent2 = BestParents[i + 1]
            Child1, Child2 = Cross_Over(Parent1, Parent2, mutation_rate)
            NewGeneration.extend([Child1, Child2])

        ParentsANDChildren.extend(NewGeneration)
        BestParents = Choose_Top_Parents(ParentsANDChildren, NumberOfParents)

        ParentsANDChildren = BestParents.copy()
        Iterations += 1

    return BestParents[0]


######################################################################################################################
########################################################################################################################
###################################                 MAIN AND READ FILES          ######################################
#######################################################################################################################
######################################################################################################################

# Fixed colors for each vehicle (now 20 vehicles with distinct colors)
# We will not use the emoji directly when calling, but we will use a unified icon
VEHICLE_STYLE = {
    'v1': {'color': '#FF6B6B'},  # Pinkish Red
    'v2': {'color': '#ba119b'},  # Turquoise
    'v3': {'color': '#00c3ff'},  # Sky Blue
    'v4': {'color': '#00ff22'},  # Soft Green
    'v5': {'color': '#ff00cc'},  # Light Purple
    'v6': {'color': '#FFD93D'},  # Bright Yellow
    'v7': {'color': '#FF9F1C'},  # Strong Orange
    'v8': {'color': '#2EC4B6'},  # Dark Turquoise
    'v9': {'color': '#6A0572'},  # Dark Purple
    'v10': {'color': '#1A535C'},  # Dark Blue-Green
    'v11': {'color': '#FF5733'},  # Fiery Red
    'v12': {'color': '#900C3F'},  # Crimson
    'v13': {'color': '#581845'},  # Dark Pink
    'v14': {'color': '#DAF7A6'},  # Light Green
    'v15': {'color': '#C70039'},  # Red
    'v16': {'color': '#900C3F'},  # Cherry Red
    'v17': {'color': '#B79B60'},  # Olive Green
    'v18': {'color': '#1E90FF'},  # Dodger Blue
    'v19': {'color': '#8A2BE2'},  # Blue Violet
    'v20': {'color': '#A52A2A'},  # Brown
}

# Unified icon for all vehicles
DEFAULT_VEHICLE_ICON = '🚗'  # Choose your preferred emoji

# Distance display scale factor (100 means multiplying the calculated distance by 100 and converting it to kilometers)
DISTANCE_DISPLAY_SCALE = 1000000  # Increased to make the drawing more visible


def draw_figure(canvas, figure):
    figure_canvas_agg = FigureCanvasTkAgg(figure, canvas)
    figure_canvas_agg.draw()

    for item in canvas.winfo_children():
        item.pack_forget()
    figure_canvas_agg.get_tk_widget().pack(side='top', fill='both', expand=1)
    return figure_canvas_agg


def calculate_distance(p1, p2):
    dx = p1[0] - p2[0]
    dy = p1[1] - p2[1]
    return math.hypot(dx, dy)


def calculate_total_route_distance(route, as_km=True, return_to_depot=False, scale_factor=1):
    """
    Calculates the total distance of a vehicle's route based on stop points.
    - route: A list of tuples in the form ((x, y), weight, priority)
    - as_km: If True, returns the distance in kilometers, otherwise in meters
    - return_to_depot: If True, includes the distance from the last point back to the depot
    - scale_factor: An additional multiplier (e.g., 100)

    Examples:
        route = [((20,20), 10, 5)]
        calculate_total_route_distance(route)                               # -> 0.03 km
        calculate_total_route_distance(route, False)                        # -> 28.28 m
        calculate_total_route_distance(route, return_to_depot=True)        # -> 56.57 m
        calculate_total_route_distance(route, as_km=True, scale_factor=100) # -> 3.0
    """
    total_m = 0.0
    current = (0, 0)

    # Exclude point (0,0) if it's not the only one
    stops = [
        s for s in route
        if isinstance(s, tuple) and isinstance(s[0], tuple)
           and (s[0] != (0, 0) or len(route) == 1)
    ]

    # Sum distances between stops
    for coords, *_ in stops:
        total_m += calculate_distance(current, coords)
        current = coords

    # Optionally add the return to the depot
    if return_to_depot and stops and current != (0, 0):
        total_m += calculate_distance(current, (0, 0))

    # Conversion and formatting
    if as_km:
        km = total_m / 1000
        return round(km * scale_factor, 2)
    return round(total_m * scale_factor, 2)


def animate_routes(ax, state, figure_agg, packages_data):
    """
    Animates vehicle routes and adds a distance box at the end.
    Handles the new format ((x, y), weight, priority).
    Uses packages_data to search for the package number.
    The animation is sped up and the vehicle icon returns to the origin point.
    """
    ax.clear()  # Clear the axes before each new animation draw
    ax.set_facecolor('#2E3440')  # Background color
    ax.set_title("Vehicle Routes Animation", color='white', fontsize=16)
    ax.tick_params(colors='white')  # Axis label colors
    ax.grid(True, linestyle='--', alpha=0.5, color='gray')  # Add grid

    # Set dynamic plot limits based on all points (including the origin point 0,0)
    all_x = [0]
    all_y = [0]
    vehicle_distances_meters = {}  # Dictionary to store calculated distances in meters

    for vehicle, vehicle_stops_list in state.items():
        # Calculate the total distance for the current vehicle (in meters)
        vehicle_distances_meters[vehicle] = calculate_total_route_distance(vehicle_stops_list)

        # Collect points to set plot boundaries, handling the new format and filtering out initial depot points
        processed_stops_for_bounds = [s for s in vehicle_stops_list if
                                      isinstance(s, tuple) and len(s) >= 1 and isinstance(s[0], tuple) and len(
                                          s[0]) >= 2 and (s[0] != (0, 0) or len(vehicle_stops_list) == 1)]

        for stop_info in processed_stops_for_bounds:
            coords = stop_info[0]  # Extract coordinates (x, y)
            all_x.append(coords[0])
            all_y.append(coords[1])

    if all_x and all_y:
        # Add margin around the points
        min_x, max_x = min(all_x), max(all_x)
        min_y, max_y = min(all_y), max(all_y)
        x_range = max_x - min_x
        y_range = max_y - min_y
        # Ensure there is a range even if all points are identical or on a straight line
        # Add a slightly larger default margin
        if x_range <= 1: x_range = 20
        if y_range <= 1: y_range = 20
        x_margin = x_range * 0.15  # 15% margin
        y_margin = y_range * 0.15  # 15% margin

        # Set the initial boundaries
        plot_min_x = min_x - x_margin
        plot_max_x = max_x + x_margin
        plot_min_y = min_y - y_margin
        plot_max_y = max_y + y_margin

        # Ensure the point (0, 0) is visible even if it's outside the calculated margin
        plot_min_x = min(plot_min_x, -x_margin / 2)
        plot_max_x = max(plot_max_x, x_margin / 2)
        plot_min_y = min(plot_min_y, -y_margin / 2)
        plot_max_y = max(plot_max_y, y_margin / 2)

        ax.set_xlim(plot_min_x, plot_max_x)
        ax.set_ylim(plot_min_y, plot_max_y)

        # Ensure that the axes are equal in scale to preserve distance proportions
        ax.set_aspect('equal', adjustable='box')
    else:
        # In case there are no points (empty paths), set default boundaries
        ax.set_xlim(-10, 10)
        ax.set_ylim(-10, 10)
        ax.set_aspect('equal', adjustable='box')

    # Draw the origin point (depot)
    ax.plot(0, 0, 'X', markersize=15, color='gold', label='The Company', zorder=5)
    ax.text(0 + 0.5, 0 + 0.5, 'The Company\n(0,0)', color='white', fontsize=8)

    # **Update the initial interface before starting the animation**
    figure_agg.draw()
    figure_agg.get_tk_widget().update_idletasks()  # This line is necessary to update the Tkinter GUI

    # Start drawing the paths for each vehicle
    for vehicle, stops_list in state.items():
        # Get the color from VEHICLE_STYLE, but use a standard icon
        style = VEHICLE_STYLE.get(vehicle, {'color': 'gray'})  # Get only the color
        current_pos = (0, 0)  # Each vehicle starts from the depot (0,0)

        # Filter out any initial representation of the depot like (0, 0, ...)
        # and make sure that the point is a tuple with the coordinates tuple as the first element
        processed_stops_for_animation = [s for s in stops_list if
                                         isinstance(s, tuple) and len(s) >= 1 and isinstance(s[0], tuple) and len(
                                             s[0]) >= 2 and (s[0] != (0, 0) or len(stops_list) == 1)]

        # Draw the lines and points for each stop
        for j, stop_info in enumerate(processed_stops_for_animation):
            next_pos = stop_info[0]  # Extract the coordinates (x, y)
            # Try to get the package number based on its data
            package_id = '?'
            # Search for the package in the entire packages_data dictionary
            # packages_data is a dictionary {package_id: ((x, y), weight, priority)}
            # stop_info is ((x, y), weight, priority)
            # So we search for stop_info in the values() of packages_data
            for pid, pkg_data in packages_data.items():
                # Compare the data extracted from the stop with the package data
                if next_pos == pkg_data[0] and stop_info[1:] == pkg_data[1:]:
                    package_id = pid
                    break  # We found the package id, we can exit the inner search

            # Draw the line connecting to the point
            line, = ax.plot([current_pos[0], next_pos[0]], [current_pos[1], next_pos[1]],
                            color=style['color'], linewidth=3, alpha=0.7)
            point, = ax.plot(next_pos[0], next_pos[1], 'o', markersize=12, color=style['color'], alpha=0.5)
            # The text displays the package number and its extracted coordinates
            priority = packages_data[package_id][2]
            text = ax.text(next_pos[0] + 0.5, next_pos[1] + 0.5,
                           f'Pkg {package_id}\n({next_pos[0]},{next_pos[1]})\n{priority}',
                           # Using the extracted next_pos
                           color='white', fontsize=8)

            # Draw the moving vehicle as text moving along the line (going to the point)
            animation_steps = 50  # Number of steps for movement between two points
            animation_delay = 0.01  # Reduce the delay to make the movement faster (was 0.02)

            for i in range(animation_steps + 1):
                interp_x = current_pos[0] + (next_pos[0] - current_pos[0]) * i / animation_steps
                interp_y = current_pos[1] + (next_pos[1] - current_pos[1]) * i / animation_steps

                # Draw the emoji using the standard vehicle icon
                car_text = ax.text(interp_x, interp_y, DEFAULT_VEHICLE_ICON, fontsize=14, zorder=10)
                figure_agg.draw()
                figure_agg.get_tk_widget().update_idletasks()  # Update Tkinter interface
                time.sleep(animation_delay)  # Use the specified delay
                car_text.remove()  # Remove the emoji to avoid duplication

            # After the vehicle movement completes, leave the point and text
            figure_agg.draw()
            figure_agg.get_tk_widget().update_idletasks()
            time.sleep(0.8)  # Short delay upon reaching the point

            current_pos = next_pos  # Update the current vehicle position

        # --- Adding the return movement to the depot after visiting the last point ---
        # First, we draw the dashed line
        if processed_stops_for_animation and current_pos != (0, 0):
            return_line, = ax.plot([current_pos[0], 0], [current_pos[1], 0],
                                   color=style['color'], linewidth=3, linestyle='--', alpha=0.7)

            # Then, we move the icon along this dashed line
            start_pos_return = current_pos
            end_pos_return = (0, 0)
            animation_steps = 50  # Same number of steps for the return
            animation_delay = 0.01  # Same delay for the return (faster)

            for i in range(animation_steps + 1):
                interp_x = start_pos_return[0] + (end_pos_return[0] - start_pos_return[0]) * i / animation_steps
                interp_y = start_pos_return[1] + (end_pos_return[1] - start_pos_return[1]) * i / animation_steps

                car_text = ax.text(interp_x, interp_y, DEFAULT_VEHICLE_ICON, fontsize=14, zorder=10)
                figure_agg.draw()
                figure_agg.get_tk_widget().update_idletasks()
                time.sleep(animation_delay)
                car_text.remove()

            # After the return movement completes
            figure_agg.draw()
            figure_agg.get_tk_widget().update_idletasks()
            time.sleep(0.3)  # Short delay after returning to the depot

    # --- Adding the distance box after the animation completes for all vehicles ---
    distance_text_lines = ["Vehicle Distances:"]
    total_overall_distance_meters = 0
    for vehicle, dist_meters in vehicle_distances_meters.items():
        # **Apply the scaling factor for display (convert from meters to kilometers, then multiply by the factor)**
        displayed_dist_km = (dist_meters / 1000.0) * DISTANCE_DISPLAY_SCALE
        distance_text_lines.append(f"{DEFAULT_VEHICLE_ICON} {vehicle}: {displayed_dist_km:.2f} km")
        total_overall_distance_meters += dist_meters  # Sum the original distance (in meters) for the total distance

    # **Apply the scaling factor to the total distance for display (convert from meters to kilometers, then multiply by the factor)**
    displayed_total_distance_km = (total_overall_distance_meters / 1000.0) * DISTANCE_DISPLAY_SCALE
    distance_text_lines.append(f"\nTotal All: {displayed_total_distance_km:.2f} km")

    distance_text = "\n".join(distance_text_lines)

    # Place the text in the top-right corner of the axes
    # We need to remove any previous distance box before adding the new one if the function is called multiple times
    for annotation in ax.texts:
        # Check if this is the distance box based on part of its text
        if annotation.get_text().startswith('Vehicle Distances:'):
            annotation.remove()
            break  # Assuming there is only one distance box

    ax.text(0.98, 0.98, distance_text,
            transform=ax.transAxes,  # Use coordinates relative to the axes (0-1)
            fontsize=9,
            color='#2E3440',  # Text color inside the box
            verticalalignment='top',  # Align text at the top
            horizontalalignment='right',  # Align text to the right
            bbox=dict(boxstyle='round,pad=0.5', facecolor='#ECEFF4', alpha=0.9),  # Box design
            zorder=6)  # Ensure the box is above other elements

    # Redraw the figure to show the text box and final result
    figure_agg.draw()
    figure_agg.get_tk_widget().update_idletasks()
    time.sleep(2.0)  # Longer pause to see the final result before the function ends


def launch_gui(best_state, loaded_packages):
    """
    Launches a graphical user interface (GUI) using PySimpleGUI to display route animation.
    Uses the provided best_state to render the animation.
    """

    if best_state is None or not loaded_packages:  # Check for required inputs
        sg.popup_error("Best state data and Package data must be provided to run the animation.")
        return

    sg.theme('DarkBlue3')  # Use a dark theme for the GUI

    # Define the layout of the animation window
    animation_layout = [
        [sg.Text("Vehicle Route Animation", font='Any 16', text_color='white')],
        [sg.HorizontalSeparator()],
        [
            sg.Column([
                [sg.Button("Run Animation", button_color=('white', '#5E81AC'), size=15, font='Any 10',
                           key='-RUN_ANIMATION-')],
                [sg.Button("Close Animation", button_color=('white', '#BF616A'), size=15, font='Any 10',
                           key='-CLOSE_ANIMATION-')]
            ], element_justification='center')  # Center-align buttons in the column
        ],
        # Canvas area for the route animation
        [sg.Canvas(key='-CANVAS-', size=(800, 600), background_color='#2E3440')]  # Canvas background color
    ]

    # Create the animation window
    animation_window = sg.Window("Route Animation",
                                 animation_layout,
                                 finalize=True,  # Required for drawing Matplotlib
                                 element_justification='center',
                                 background_color='#2E3440',  # Window background color
                                 resizable=True)  # Allow window resizing

    canvas_elem = animation_window['-CANVAS-']
    canvas = canvas_elem.TKCanvas

    # Create the Matplotlib figure and axes once during initialization
    fig, ax = plt.subplots(figsize=(8, 8), facecolor='#2E3440')
    figure_agg = draw_figure(canvas, fig)

    # Event loop for the animation window
    while True:
        event, values = animation_window.read()

        if event in (sg.WIN_CLOSED, '-CLOSE_ANIMATION-'):
            break

        if event == '-RUN_ANIMATION-':
            # Use the pre-created figure and axes
            # Pass the route state (best_state) and package data to the animation function
            animate_routes(ax, best_state, figure_agg, loaded_packages)

    animation_window.close()
    plt.close('all')  # Close all Matplotlib figures when the window is closed


def show_algorithm_selection_window():
    """Opens a new window for algorithm selection and parameter input with enhanced styling."""

    # Apply a dark theme
    sg.theme('DarkBlue')  # يمكنك تجربة ثيمات داكنة أخرى مثل 'DarkGrey8', 'Black', 'DarkAmber'

    # Define the layout with red text color and improved button styling
    algo_selection_layout = [
        [sg.Text('Select Algorithm and Parameters', text_color='red', font=('Helvetica', 14, 'bold'),
                 justification='center', expand_x=True)],
        [sg.HorizontalSeparator()],
        [
            sg.Radio('Simulated Annealing (SA)', "RADIO_ALGO", default=True, key='-ALGO_SA-', text_color='red',
                     enable_events=True),
            sg.Radio('Genetic Algorithm (GA)', "RADIO_ALGO", key='-ALGO_GA-', text_color='red', enable_events=True)
        ],
        [sg.HorizontalSeparator()],
        [sg.Text('SA Parameters:', key='-SA_PARAMS_TEXT-', text_color='red', font=('Helvetica', 12, 'underline'))],
        [
            sg.Text('Cooling Rate (0.90 - 0.99):', text_color='red'),
            sg.Slider(range=(90, 99), default_value=95, orientation='h', size=(20, 15), key='-SA_COOLING_RATE_SLIDER-',
                      enable_events=True),
            sg.Text('0.95', size=(5, 1), key='-SA_COOLING_RATE_VALUE-', text_color='red')  # لعرض القيمة الحالية
        ],
        [sg.HorizontalSeparator()],
        [sg.Text('GA Parameters:', key='-GA_PARAMS_TEXT-', visible=False, text_color='red',
                 font=('Helvetica', 12, 'underline'))],  # مخفي مبدئياً
        [
            sg.Text('Population Size (50 - 100):', key='-GA_POP_SIZE_TEXT-', visible=False, text_color='red'),
            # مخفي مبدئياً
            sg.Slider(range=(50, 100), default_value=75, orientation='h', size=(20, 15), key='-GA_POP_SIZE_SLIDER-',
                      visible=False, enable_events=True),  # مخفي مبدئياً
            sg.Text('75', size=(5, 1), key='-GA_POP_SIZE_VALUE-', visible=False, text_color='red')
            # لعرض القيمة الحالية، مخفي مبدئياً
        ],
        [
            sg.Text('Mutation Rate (0.01 - 0.1):', key='-GA_MUT_RATE_TEXT-', visible=False, text_color='red'),
            # مخفي مبدئياً
            sg.Slider(range=(1, 10), default_value=5, orientation='h', size=(20, 15), key='-GA_MUT_RATE_SLIDER-',
                      visible=False, enable_events=True),  # مخفي مبدئياً (نضرب في 100 لتسهيل استخدام السلايدر)
            sg.Text('0.05', size=(5, 1), key='-GA_MUT_RATE_VALUE-', visible=False, text_color='red')
            # لعرض القيمة الحالية، مخفي مبدئياً
        ],
        [sg.HorizontalSeparator()],
        [
            # تصميم زر Start Algorithm بلون أخضر داكن للخلفية ونص أبيض وخط عريض
            sg.Button('Start Algorithm', key='-START_ALGO-', button_color=('white', 'darkgreen'),
                      font=('Helvetica', 10, 'bold')),
            # تصميم زر Cancel بلون أحمر داكن للخلفية ونص أبيض وخط عريض
            sg.Button('Cancel', button_color=('white', 'darkred'), font=('Helvetica', 10, 'bold'))
        ]
    ]

    # Create the window, making it modal and setting a larger size
    algo_window = sg.Window('Algorithm Selection', algo_selection_layout, modal=True,
                            size=(800, 500))  # تم تكبير النافذة

    selected_algo = 'SA'  # الافتراضي
    cooling_rate = 0.95  # الافتراضي
    population_size = 75  # الافتراضي
    mutation_rate = 0.05  # الافتراضي

    # --- Event Loop ---
    while True:
        event, values = algo_window.read()

        if event in (sg.WINDOW_CLOSED, 'Cancel'):
            break  # يخرج من الحلقة ويعيد None, None

        # --- Handle Algorithm Selection ---
        if event == '-ALGO_SA-':
            selected_algo = 'SA'
            # إظهار عناصر SA وإخفاء عناصر GA
            algo_window['-SA_PARAMS_TEXT-'].update(visible=True)
            algo_window['-SA_COOLING_RATE_SLIDER-'].update(visible=True)
            algo_window['-SA_COOLING_RATE_VALUE-'].update(visible=True)

            algo_window['-GA_PARAMS_TEXT-'].update(visible=False)
            algo_window['-GA_POP_SIZE_TEXT-'].update(visible=False)
            algo_window['-GA_POP_SIZE_SLIDER-'].update(visible=False)
            algo_window['-GA_POP_SIZE_VALUE-'].update(visible=False)
            algo_window['-GA_MUT_RATE_TEXT-'].update(visible=False)
            algo_window['-GA_MUT_RATE_SLIDER-'].update(visible=False)
            algo_window['-GA_MUT_RATE_VALUE-'].update(visible=False)

        elif event == '-ALGO_GA-':
            selected_algo = 'GA'
            # إظهار عناصر GA وإخفاء عناصر SA
            algo_window['-SA_PARAMS_TEXT-'].update(visible=False)
            algo_window['-SA_COOLING_RATE_SLIDER-'].update(visible=False)
            algo_window['-SA_COOLING_RATE_VALUE-'].update(visible=False)

            algo_window['-GA_PARAMS_TEXT-'].update(visible=True)
            algo_window['-GA_POP_SIZE_TEXT-'].update(visible=True)
            algo_window['-GA_POP_SIZE_SLIDER-'].update(visible=True)
            # تحديث القيمة المعروضة فوراً عند تغيير الراديو
            current_pop_size = int(values.get('-GA_POP_SIZE_SLIDER-', 75))
            algo_window['-GA_POP_SIZE_VALUE-'].update(current_pop_size)
            algo_window['-GA_POP_SIZE_VALUE-'].update(visible=True)

            algo_window['-GA_MUT_RATE_TEXT-'].update(visible=True)
            algo_window['-GA_MUT_RATE_SLIDER-'].update(visible=True)
            # تحديث القيمة المعروضة فوراً عند تغيير الراديو
            current_mut_rate = values.get('-GA_MUT_RATE_SLIDER-', 5) / 100.0
            algo_window['-GA_MUT_RATE_VALUE-'].update(f'{current_mut_rate:.2f}')
            algo_window['-GA_MUT_RATE_VALUE-'].update(visible=True)

        # --- Handle Slider Value Updates ---
        if event == '-SA_COOLING_RATE_SLIDER-':
            cooling_rate = values['-SA_COOLING_RATE_SLIDER-'] / 100.0  # تحويل قيمة السلايدر
            algo_window['-SA_COOLING_RATE_VALUE-'].update(f'{cooling_rate:.2f}')

        if event == '-GA_POP_SIZE_SLIDER-':
            population_size = int(values['-GA_POP_SIZE_SLIDER-'])
            algo_window['-GA_POP_SIZE_VALUE-'].update(population_size)

        if event == '-GA_MUT_RATE_SLIDER-':
            mutation_rate = values['-GA_MUT_RATE_SLIDER-'] / 100.0  # تحويل قيمة السلايدر
            algo_window['-GA_MUT_RATE_VALUE-'].update(f'{mutation_rate:.2f}')

        # --- Handle Start Button ---
        if event == '-START_ALGO-':
            # جمع القيم النهائية من عناصر التحكم
            if selected_algo == 'SA':
                cooling_rate = values.get('-SA_COOLING_RATE_SLIDER-', 95) / 100.0
                population_size = None
                mutation_rate = None
            elif selected_algo == 'GA':
                cooling_rate = None
                population_size = int(values.get('-GA_POP_SIZE_SLIDER-', 75))
                mutation_rate = values.get('-GA_MUT_RATE_SLIDER-', 5) / 100.0

            # إغلاق النافذة وإرجاع الخيار والمعاملات
            algo_window.close()
            return selected_algo, cooling_rate, population_size, mutation_rate

    # --- End of Event Loop ---
    algo_window.close()
    return None, None, None, None  # إرجاع None إذا تم الإلغاء


def run_selected_algorithm(algorithm_name, vehicles_data, packages_data, cooling_rate, population_size, mutation_rate):
    print(f"Running {algorithm_name} 5 times to find the best state...")
    list_of_results = []
    best_state = {}
    best_distance = 100000.0
    check_total_capacity_vs_packages(vehicles_data, packages_data, tolerance_percent=20)
    if algorithm_name == 'SA':
        current_state = initial_state(vehicles_data, packages_data)
        if  current_state is None :
            print("Can not find State")
            exit(0)
        fake_curr = deepcopy(current_state)
        for i in range(70):
            print(f"SA Run {i + 1}...")
            current_state = simulated_annealing(current_state, cooling_rate=cooling_rate)
            list_of_results.append(current_state)
            print(cooling_rate)
    elif algorithm_name == 'GA':

        for i in range(2):
            print(f"GA Run {i + 1}...")
            current_state = Genetic_Algorithm(mutation_rate=mutation_rate, population_size=population_size)
            distance = Distance(current_state)
            print(current_state)
            print(f" best hamed   Distance: {distance:.2f}")
            print("Goal State : ", current_state)
            print(mutation_rate)
        assigned_packages = set()
        for vehicle_packages in current_state.values():
            for pkg in vehicle_packages:
                if isinstance(pkg, tuple) and len(pkg) == 3:
                    coords, weight, priority = pkg
                    for pkg_id, data in packages_data.items():
                        if data == (coords, weight, priority):
                            assigned_packages.add(pkg_id)
                            break

        print("Packages not assigned to any vehicle:")
        for pkg_id in packages_data:
            if pkg_id not in assigned_packages:
                print(f"Package {pkg_id} - Data: {packages_data[pkg_id]}")
        return current_state

    else:
        raise ValueError(f"Unsupported algorithm: {algorithm_name}")

    goal_distance = 100000.0
    goal_state = {}

    for i in range(len(list_of_results)):
        for vehicle, locations in list_of_results[i].items():
            for loc in locations:
                if loc != (0, 0, 0, 0):
                    print(list_of_results[i])
                    dist = Distance(list_of_results[i])
                    if dist < goal_distance:
                        goal_distance = dist
                        goal_state = list_of_results[i]
    assigned_packages = set()
    for vehicle_packages in current_state.values():
        for pkg in vehicle_packages:
            if isinstance(pkg, tuple) and len(pkg) == 3:
                coords, weight, priority = pkg
                for pkg_id, data in packages_data.items():
                    if data == (coords, weight, priority):
                        assigned_packages.add(pkg_id)
                        break

    print("Packages not assigned to any vehicle:")
    for pkg_id in packages_data:
        if pkg_id not in assigned_packages:
            print(f"Package {pkg_id} - Data: {packages_data[pkg_id]}")
    print(f"Best distance found: {goal_distance:.2f}")
    print("Goal State : ", goal_state)
    return goal_state


def load_vehicles(file_path):
    """Loads vehicle data from a file."""

    vehicles_data = {}
    try:
        with open(file_path) as f:
            for line in f:
                line = line.strip()
                if not line:  # Skip empty lines
                    continue
                try:
                    key, value = line.split(",")
                    key = key.strip()
                    weight_str = value.strip().replace("kg", "")
                    if int(weight_str) > 0:
                        vehicles_data[key] = int(weight_str)
                    else:
                        sg.popup_error(
                            f"Error parsing line in Vehicles file: {line}. Expected format: VehicleName,Weightkg")
                        return None  # Return None to indicate loading failure
                except ValueError:
                    # Error in line format
                    sg.popup_error(
                        f"Error parsing line in Vehicles file: {line}. Expected format: VehicleName,Weightkg")
                    return None  # Return None to indicate loading failure
    except FileNotFoundError:
        sg.popup_error(f"Error: Vehicles file not found at {file_path}")
        return None
    except Exception as e:
        sg.popup_error(f"An unexpected error occurred loading Vehicles: {e}")
        return None
    return vehicles_data


def load_packages(file_path):
    """Loads package data from a file."""

    packages_data = {}
    try:
        with open(file_path) as f:
            for i, line in enumerate(f, start=1):
                line = line.strip()
                if not line:  # Skip empty lines
                    continue
                parts = line.split(",")
                if len(parts) != 4:
                    sg.popup_error(
                        f"Error parsing line in Packages file: {line}. Expected format: x,y,weightkg,priority")
                    return None  # Return None to indicate loading failure

                try:
                    x = int(parts[0].strip())
                    y = int(parts[1].strip())
                    weight_str = parts[2].replace("kg", "").strip()
                    if int(weight_str) > 0:
                        weight = int(weight_str)  # Convert to int
                    else:
                        sg.popup_error(f"Error, data in Package {i}: {line}. Check numbers.")
                        return None
                    priority = int(parts[3].strip())
                except ValueError:
                    sg.popup_error(f"Error, data in Package {i}: {line}. Check numbers.")
                    return None

                # Validate coordinates
                if not (0 <= x <= 100 and 0 <= y <= 100):
                    sg.popup_error(f"Error: Coordinates out of range (0-100) for Package {i}: ({x}, {y})")
                    return None

                # Validate priority
                if not (1 <= priority <= 5):
                    sg.popup_error(f"Error: Priority out of range (1-5) for Package {i}: {priority}")
                    return None

                # Store package data in the required format: ((x, y), weight, priority)
                packages_data[i] = ((x, y), weight, priority)

    except FileNotFoundError:
        sg.popup_error(f"Error: Packages file not found at {file_path}")
        return None
    except Exception as e:
        sg.popup_error(f"An unexpected error occurred loading Packages: {e}")
        return None
    return packages_data


# --- Color constants (make sure these are defined at the beginning of your main file) ---
COLOR_BG_BLACK = '#000000'  # Main black background for windows
COLOR_OUTPUT_BG_DARK = '#1A1A1A'  # Background of the output area (slightly darker than black)
COLOR_BUTTON_RUN = '#5E81AC'  # Run button color (bluish purple)
COLOR_BUTTON_CLOSE = '#BF616A'  # Close button color (pinkish red)
COLOR_TEXT_LIGHT = '#ECEFF4'  # Light text color (snowy)
COLOR_ACCENT = '#88C0D0'  # Accent color (sky blue)
COLOR_SEPARATOR = '#4C566A'  # Separator color (slightly darker)
COLOR_STATUS_OK = '#A3BE8C'  # Success status color (green)
COLOR_STATUS_ERROR = '#BF616A'  # Error status color (red)


def main():
    """Sets up and runs the main PySimpleGUI interface with enhanced styling and black background."""
    global Vehicles, Packages, undeliverable_packages  # Indicating that we are using global variables

    # Apply a dark theme as a base and set global options
    sg.theme('SystemDefaultForReal')  # Use the system theme as a base and modify it
    sg.set_options(element_padding=(8, 8),  # Increase default spacing around elements
                   button_color=('white', COLOR_BUTTON_RUN),  # Default button color
                   text_color=COLOR_TEXT_LIGHT  # Default text color
                   )

    # GUI Layout Definition (Main Window)
    layout = [
        [
            sg.Text('Optimization Strategies \n for Local Package Delivery Operations',
                    text_color=COLOR_ACCENT,  # Accent color for the title
                    font=('Any 24 bold'),  # Larger and very bold font
                    justification='center',
                    expand_x=True)  # Make the title stretch to fill the width
        ],
        [sg.HorizontalSeparator(color=COLOR_SEPARATOR)],  # Horizontal separator with matching color
        [sg.Text('Load Data Files:', font=('Any 12 bold'), text_color=COLOR_ACCENT)],  # Section title for loading
        [
            sg.Column([  # Using a column to group the vehicle load button and its status
                [
                    sg.Button('Load Vehicles File',
                              key='-LOAD_VEHICLES-',
                              font=('Any 10 bold'),
                              size=(20, 1),
                              button_color=('white', COLOR_BUTTON_RUN)),  # Background and text color

                    sg.Text('No file loaded',
                            size=(30, 1),  # Increase status text width
                            key='-V_STATUS-',
                            text_color=COLOR_STATUS_ERROR,  # Initially error color
                            font=('Any 10'))
                ]
            ], expand_x=True)
        ],

        [
            sg.Column([  # Using a column to group the package load button and its status
                [
                    sg.Button('Load Packages File',
                              key='-LOAD_PACKAGES-',
                              font=('Any 10 bold'),
                              size=(20, 1),  # Uniform size for load buttons
                              button_color=('white', COLOR_BUTTON_RUN)),  # Text and background color

                    sg.Text('No file loaded',
                            size=(30, 1),  # Increase status text width
                            key='-P_STATUS-',
                            text_color=COLOR_STATUS_ERROR,  # Initially error color
                            font=('Any 10'))
                ]
            ], expand_x=True)
        ],
        [sg.HorizontalSeparator(color=COLOR_SEPARATOR)],
        [sg.Text('Algorithm Output:', font=('Any 12 bold'), text_color=COLOR_ACCENT)],  # Section title for output
        [
            sg.Multiline(size=(90, 20),  # Increase display area size
                         key='-OUTPUT-',
                         autoscroll=True,
                         disabled=True,  # Keep it read-only
                         background_color=COLOR_OUTPUT_BG_DARK,  # Dark background for output area
                         text_color=COLOR_TEXT_LIGHT,  # Light text color for results
                         font=('Consolas', 10))  # Monospace font for better formatting if needed
        ],

        [sg.HorizontalSeparator(color=COLOR_SEPARATOR)],
        [
            sg.Column([  # Using a column to group action buttons and align them in the center
                [
                    sg.Button('Select Algorithm & Run',
                              key='-RUN_ALGO_SELECTION-',
                              disabled=True,  # Remains disabled until files are loaded
                              font=('Any 11 bold'),
                              size=(22, 1),  # Uniform size for action buttons
                              button_color=('white', COLOR_BUTTON_RUN)),  # Custom color

                    sg.Button('Exit',
                              font=('Any 11 bold'),
                              size=(22, 1),  # Uniform size for action buttons
                              button_color=('white', COLOR_BUTTON_CLOSE))  # Custom color for the exit button
                ]
            ], element_justification='center', expand_x=True)  # Center alignment and stretch
        ]
    ]

    # Create the Main Window
    window = sg.Window('Vehicle Routing Interface',  # Clearer window title
                       layout,
                       background_color=COLOR_BG_BLACK,  # Apply black background color
                       resizable=False)  # Main window is usually not freely resizable

    # Event Loop for the Main Window
    while True:
        event, values = window.read()

        # End program if user closes window or presses the Exit button
        if event in (sg.WINDOW_CLOSED, 'Exit'):
            break

        if event == '-LOAD_VEHICLES-':
            file_path = sg.popup_get_file('Select Vehicles.txt', file_types=(('Text Files', '*.txt'),))
            if file_path:
                vehicles_result = load_vehicles(file_path)
                if vehicles_result is not None:
                    Vehicles = vehicles_result  # Store successfully loaded data
                    window['-V_STATUS-'].update(f'Vehicles loaded from: {file_path}',
                                                text_color=COLOR_STATUS_OK)  # Success color
                    window['-OUTPUT-'].print('\n--- Loaded Vehicles ---',
                                             text_color=COLOR_ACCENT)  # Output section title with accent color
                    for v, w in Vehicles.items():
                        window['-OUTPUT-'].print(f"{v}: {w} kg", text_color=COLOR_TEXT_LIGHT)  # Result text color
                    # Enable "Select Algorithm & Run" button if Packages have already been loaded

                    if Packages is not None:
                        window['-RUN_ALGO_SELECTION-'].update(disabled=False)
                else:
                    Vehicles = None  # Ensure the variable is empty in case of an error
                    window['-V_STATUS-'].update('Error loading Vehicles', text_color=COLOR_STATUS_ERROR)  # Error color
                    window['-OUTPUT-'].print('\n--- Error loading Vehicles ---',
                                             text_color=COLOR_STATUS_ERROR)  # Error text color

        if event == '-LOAD_PACKAGES-':
            # Clear the list of undeliverable packages before each new load operation
            undeliverable_packages = []
            file_path = sg.popup_get_file('Select Packages.txt', file_types=(('Text Files', '*.txt'),))
            if file_path:
                # Ensure that the load_packages function updates the global undeliverable_packages
                packages_result = load_packages(file_path)
                if packages_result is not None:
                    Packages = packages_result  # Store the successfully loaded data
                    window['-P_STATUS-'].update(f'Packages loaded from: {file_path}',
                                                text_color=COLOR_STATUS_OK)  # Success color
                    window['-OUTPUT-'].print('\n--- Loaded Packages ---',
                                             text_color=COLOR_ACCENT)  # Section title with a highlight color

                    # Displaying loaded packages
                    for pid, data in Packages.items():
                        coords, wt, pr = data
                        window['-OUTPUT-'].print(
                            f"Package {pid}: Coordinates: {coords}, Weight: {wt} kg, Priority: {pr}",
                            text_color=COLOR_TEXT_LIGHT)  # Result text color

                    # Displaying undeliverable packages
                    if undeliverable_packages:
                        window['-OUTPUT-'].print('\n--- Undeliverable Packages ---',
                                                 text_color=COLOR_STATUS_ERROR)  # Section title with an error color
                        for pkg in undeliverable_packages:
                            coords, wt, pr = pkg  # Assuming each undeliverable package is a tuple with (coords, weight, priority)
                            window['-OUTPUT-'].print(f"Package: Coordinates: {coords}, Weight: {wt} kg, Priority: {pr}",
                                                     text_color=COLOR_STATUS_ERROR)  # Error text color

                    # Display undeliverable packages after successful load
                    if undeliverable_packages:
                        window['-OUTPUT-'].print('\n--- Undeliverable Packages ---',
                                                 text_color=COLOR_STATUS_ERROR)  # Section title in error color
                        for pkg in undeliverable_packages:
                            window['-OUTPUT-'].print(
                                f"Package {pkg} could not be delivered (Weight exceeds vehicle capacity).",
                                text_color=COLOR_STATUS_ERROR)  # Error text color
                        window['-P_STATUS-'].update(f'{len(undeliverable_packages)} undeliverable packages found.',
                                                    text_color=COLOR_STATUS_ERROR)  # Error status for undeliverable packages

                    # Enable the Select Algorithm & Run button if Vehicles have already been loaded
                    if Vehicles is not None:
                        window['-RUN_ALGO_SELECTION-'].update(disabled=False)


                else:
                    Packages = None  # Ensure the variable is empty in case of an error
                    window['-P_STATUS-'].update('Error loading Packages', text_color=COLOR_STATUS_ERROR)  # Error color
                    window['-OUTPUT-'].print('\n--- Error loading Packages ---',
                                             text_color=COLOR_STATUS_ERROR)  # Error text color

        if event == '-RUN_ALGO_SELECTION-':
            # This part is only reachable if the button is enabled, meaning files were loaded
            if Vehicles is None or Packages is None:
                sg.popup_error("Please load both Vehicles and Packages files first.")
                # Re-disable the button in case it was incorrectly disabled (safety precaution)
                window['-RUN_ALGO_SELECTION-'].update(disabled=True)
                continue  # Skip the rest of the event if files are not loaded

            # Open the algorithm selection window
            selected_algo, cooling_rate, population_size, mutation_rate = show_algorithm_selection_window()

            if selected_algo:  # If not cancelled from the second window
                window['-OUTPUT-'].print(f'\n--- Selected {selected_algo} Algorithm ---',
                                         text_color=COLOR_ACCENT)  # Section title with highlight color
                window['-OUTPUT-'].print('Parameters:', text_color=COLOR_TEXT_LIGHT)  # Result text color
                if selected_algo == 'SA':
                    window['-OUTPUT-'].print(f'  Cooling Rate: {cooling_rate}',
                                             text_color=COLOR_TEXT_LIGHT)  # Result text color
                elif selected_algo == 'GA':
                    window['-OUTPUT-'].print(f'  Population Size: {population_size}',
                                             text_color=COLOR_TEXT_LIGHT)  # Result text color
                    window['-OUTPUT-'].print(f'  Mutation Rate: {mutation_rate}',
                                             text_color=COLOR_TEXT_LIGHT)  # Result text color

                window['-OUTPUT-'].print('\n--- Running Algorithm ---',
                                         text_color=COLOR_ACCENT)  # Section title with highlight color

                # TODO: Replace this placeholder call with your actual algorithm execution
                # Call the placeholder function to simulate running the algorithm
                # Ensure this function receives the data and parameters correctly
                best_state_result = run_selected_algorithm(
                    selected_algo,
                    Vehicles,  # Pass the loaded Vehicles data
                    Packages,  # Pass the loaded Packages data
                    cooling_rate=cooling_rate,
                    population_size=population_size,
                    mutation_rate=mutation_rate
                )

                if best_state_result is not None:
                    window['-OUTPUT-'].print('--- Algorithm Run Complete ---',
                                             text_color=COLOR_ACCENT)  # Section title with highlight color
                    window['-OUTPUT-'].print('\n--- Showing Route Animation ---',
                                             text_color=COLOR_ACCENT)  # Section title with highlight color
                    # Pass the result of the algorithm (best_state_result) and the loaded Packages to launch_gui
                    launch_gui(best_state_result, Packages)
                else:
                    window['-OUTPUT-'].print('--- Algorithm Run Failed or Returned No Solution ---',
                                             text_color=COLOR_STATUS_ERROR)  # Error color

            else:
                window['-OUTPUT-'].print('\n--- Algorithm selection cancelled ---',
                                         text_color=COLOR_TEXT_LIGHT)  # Normal text color
    # Close the main window
    window.close()


# This is where the script execution starts when run directly
if __name__ == "__main__":
    main()
    print(Vehicles)
