
import random


def random_chromosome():
    return {
        "pinch_threshold": random.uniform(0.02, 0.08),
        "smoothing": random.uniform(2.0, 10.0),
        "click_cooldown": random.uniform(0.2, 0.8),
    }


def fitness_function(chrom):
    accuracy_score = max(0.0, 1.0 - abs(chrom["pinch_threshold"] - 0.045) / 0.045)
    smoothness_score = max(0.0, 1.0 - abs(chrom["smoothing"] - 5.0) / 5.0)
    response_score = max(0.0, 1.0 - abs(chrom["click_cooldown"] - 0.45) / 0.45)
    return 0.5 * accuracy_score + 0.3 * smoothness_score + 0.2 * response_score


def tournament_selection(population, k=3):
    candidates = random.sample(population, k)
    return max(candidates, key=fitness_function)


def crossover(parent_a, parent_b):
    keys = list(parent_a.keys())
    split = random.randint(1, len(keys) - 1)
    child = {}
    for i, key in enumerate(keys):
        child[key] = parent_a[key] if i < split else parent_b[key]
    return child


def mutate(chrom, mutation_rate=0.15):
    if random.random() < mutation_rate:
        chrom["pinch_threshold"] = max(0.02, min(0.08, chrom["pinch_threshold"] + random.uniform(-0.005, 0.005)))
    if random.random() < mutation_rate:
        chrom["smoothing"] = max(2.0, min(10.0, chrom["smoothing"] + random.uniform(-0.8, 0.8)))
    if random.random() < mutation_rate:
        chrom["click_cooldown"] = max(0.2, min(0.8, chrom["click_cooldown"] + random.uniform(-0.05, 0.05)))
    return chrom


def optimize_parameters(pop_size=20, generations=25):
    population = [random_chromosome() for _ in range(pop_size)]

    for gen in range(1, generations + 1):
        new_population = []
        for _ in range(pop_size):
            p1 = tournament_selection(population)
            p2 = tournament_selection(population)
            child = mutate(crossover(p1, p2))
            new_population.append(child)
        population = new_population
        best = max(population, key=fitness_function)
        if gen % 5 == 0 or gen == generations:
            print(f"Generation {gen:02d} | Best Fitness: {fitness_function(best):.4f} | {best}")

    return max(population, key=fitness_function)


if __name__ == "__main__":
    best_params = optimize_parameters()
    print("\nOptimized Gesture Controller Parameters:")
    for k, v in best_params.items():
        print(f"  {k}: {v:.4f}")
