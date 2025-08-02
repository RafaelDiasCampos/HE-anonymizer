import sys
import time
import numpy as np
import tenseal as ts

def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <number_of_floats>")
        sys.exit(1)

    try:
        n = int(sys.argv[1])
        if n <= 0:
            raise ValueError()
    except ValueError:
        print("Please provide a positive integer for the number of floats.")
        sys.exit(1)

    # Generate n random floats
    data = np.random.uniform(low=-10.0, high=10.0, size=n).tolist()

    # Create CKKS context
    context = ts.context(
        ts.SCHEME_TYPE.CKKS,
        poly_modulus_degree=8192,
        coeff_mod_bit_sizes=[60, 40, 40, 60]
    )

    context.global_scale = 2**40
    context.generate_galois_keys()

    # Measure encryption time
    start_time = time.time()
    
    for i in range(n):
        _ = ts.ckks_vector(context, [data[i]])  # Encrypt each float individually

    end_time = time.time()
    elapsed_time = end_time - start_time
    encryptions_per_second = n / elapsed_time if elapsed_time > 0 else float('inf')

    print(f"Encrypted {n} floats in {elapsed_time:.6f} seconds.")
    print(f"Encryptions per second: {encryptions_per_second:.2f}")

if __name__ == "__main__":
    main()
