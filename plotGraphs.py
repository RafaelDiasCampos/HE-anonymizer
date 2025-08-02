import matplotlib.pyplot as plt
import numpy as np
import json

def plot_malicious_devices(data, base_data_value = 10, output_file="graphs/malicious_devices_plot.png"):
    plt.style.use('seaborn-v0_8-paper')  # Optional style for better aesthetics

    fig, axs = plt.subplots(2, 2, figsize=(10, 8), dpi=300)  # High DPI for paper
    axs = axs.flatten()

    for idx, entry in enumerate(data):
        n_evaluators = entry['n_evaluators']
        y_normal = np.array(entry['results_normal']) / base_data_value
        y_filtered = np.array(entry['results_filtered']) / base_data_value

        num_points = len(y_normal)
        x_percent = np.linspace(0, 100, num_points)

        ax = axs[idx]

        ax.plot(x_percent, y_normal, marker='o', linewidth=2, markersize=4, label='Without Filtering')
        ax.plot(x_percent, y_filtered, marker='s', linewidth=2, markersize=4, label='With Filtering')

        ax.set_title(f'Evaluators: {n_evaluators}', fontsize=12)
        ax.set_xlabel('Malicious Devices (%)', fontsize=10)
        ax.set_ylabel('Obtained Data (normalized)', fontsize=10)

        ax.legend(fontsize=8)
        ax.grid(True, linestyle='--', alpha=0.7)

        # Make ticks larger
        ax.tick_params(axis='both', which='major', labelsize=8)

    # Hide unused subplots if data has less than 4 entries
    for idx in range(len(data), 4):
        fig.delaxes(axs[idx])
        
    # Add main title
    fig.suptitle('Deviation of Calculated Mean in the Presence of Malicious Devices', fontsize=14, fontweight='bold')

    fig.tight_layout(pad=2.0)
    plt.savefig(output_file, bbox_inches='tight')
    print(f"Plot saved as {output_file}")
    
def plot_malicious_devices_error(data, base_data_value = 10, output_file="graphs/malicious_devices_plot_error.png"):
    plt.style.use('seaborn-v0_8-paper')  # Optional style for better aesthetics

    fig, axs = plt.subplots(2, 2, figsize=(10, 8), dpi=300)  # High DPI for paper
    axs = axs.flatten()

    for idx, entry in enumerate(data):
        n_evaluators = entry['n_evaluators']
        y_normal = np.array(entry['results_normal']) / base_data_value
        y_filtered = np.array(entry['results_filtered']) / base_data_value
        
        y_normal = y_normal - 1
        y_filtered = y_filtered - 1

        num_points = len(y_normal)
        x_percent = np.linspace(0, 100, num_points)

        ax = axs[idx]

        ax.plot(x_percent, y_normal, marker='o', linewidth=2, markersize=4, label='Without Filtering')
        ax.plot(x_percent, y_filtered, marker='s', linewidth=2, markersize=4, label='With Filtering')

        ax.set_title(f'Evaluators: {n_evaluators}', fontsize=12)
        ax.set_xlabel('Malicious devices (%)', fontsize=10)
        ax.set_ylabel('Error in the obtained data (normalized)', fontsize=10)

        ax.legend(fontsize=8)
        ax.grid(True, linestyle='--', alpha=0.7)

        # Make ticks larger
        ax.tick_params(axis='both', which='major', labelsize=8)

    # Hide unused subplots if data has less than 4 entries
    for idx in range(len(data), 4):
        fig.delaxes(axs[idx])
        
    # Add main title
    fig.suptitle('Error of Calculated Mean in the Presence of Malicious Devices', fontsize=14, fontweight='bold')

    fig.tight_layout(pad=2.0)
    plt.savefig(output_file, bbox_inches='tight')
    print(f"Plot saved as {output_file}")
    
def plot_malicious_evaluators(data, base_data_value = 10, output_file="graphs/malicious_evaluators_plot.png"):
    plt.style.use('seaborn-v0_8-paper')  # Optional style for better aesthetics

    fig, axs = plt.subplots(2, 2, figsize=(10, 8), dpi=300)  # High DPI for paper
    axs = axs.flatten()

    for idx, entry in enumerate(data):
        n_evaluators = entry['n_evaluators']
        y_normal = np.array(entry['results_normal']) / base_data_value
        y_filtered = np.array(entry['results_filtered']) / base_data_value

        num_points = len(y_normal)
        x_percent = np.linspace(0, 100, num_points)

        ax = axs[idx]

        ax.plot(x_percent, y_normal, marker='o', linewidth=2, markersize=4, label='Without Filtering')
        ax.plot(x_percent, y_filtered, marker='s', linewidth=2, markersize=4, label='With Filtering')

        ax.set_title(f'Evaluators: {n_evaluators}', fontsize=12)
        ax.set_xlabel('Malicious Evaluators (%)', fontsize=10)
        ax.set_ylabel('Obtained Data (normalized)', fontsize=10)

        ax.legend(fontsize=8)
        ax.grid(True, linestyle='--', alpha=0.7)

        # Make ticks larger
        ax.tick_params(axis='both', which='major', labelsize=8)

    # Hide unused subplots if data has less than 4 entries
    for idx in range(len(data), 4):
        fig.delaxes(axs[idx])
        
    # Add main title
    fig.suptitle('Deviation of Calculated Mean in the Presence of Malicious Evaluators', fontsize=14, fontweight='bold')

    fig.tight_layout(pad=2.0)
    plt.savefig(output_file, bbox_inches='tight')
    print(f"Plot saved as {output_file}")
    
def plot_malicious_evaluators_error(data, base_data_value = 10, output_file="graphs/malicious_evaluators_plot_error.png"):
    plt.style.use('seaborn-v0_8-paper')  # Optional style for better aesthetics

    fig, axs = plt.subplots(2, 2, figsize=(10, 8), dpi=300)  # High DPI for paper
    axs = axs.flatten()

    for idx, entry in enumerate(data):
        n_evaluators = entry['n_evaluators']
        y_normal = np.array(entry['results_normal']) / base_data_value
        y_filtered = np.array(entry['results_filtered']) / base_data_value
        
        y_normal = y_normal - 1
        y_filtered = y_filtered - 1

        num_points = len(y_normal)
        x_percent = np.linspace(0, 100, num_points)

        ax = axs[idx]

        ax.plot(x_percent, y_normal, marker='o', linewidth=2, markersize=4, label='Without Filtering')
        ax.plot(x_percent, y_filtered, marker='s', linewidth=2, markersize=4, label='With Filtering')

        ax.set_title(f'Evaluators: {n_evaluators}', fontsize=12)
        ax.set_xlabel('Malicious evaluators (%)', fontsize=10)
        ax.set_ylabel('Error in the obtained data (normalized)', fontsize=10)

        ax.legend(fontsize=8)
        ax.grid(True, linestyle='--', alpha=0.7)

        # Make ticks larger
        ax.tick_params(axis='both', which='major', labelsize=8)

    # Hide unused subplots if data has less than 4 entries
    for idx in range(len(data), 4):
        fig.delaxes(axs[idx])
        
    # Add main title
    fig.suptitle('Error of Calculated Mean in the Presence of Malicious Evaluators', fontsize=14, fontweight='bold')

    fig.tight_layout(pad=2.0)
    plt.savefig(output_file, bbox_inches='tight')
    print(f"Plot saved as {output_file}")
    
def plot_raspberry_pi_performance(data, output_file="graphs/rpi_performance.png"):
    plt.style.use('seaborn-v0_8-paper')  # Consistent style for publications

    # Prepare data
    devices = list(data.keys())
    performance = list(data.values())
    x_pos = np.arange(len(devices))

    # Plot setup
    fig, ax = plt.subplots(figsize=(8, 5), dpi=300)
    bars = ax.bar(x_pos, performance, color=["#4CAF50", "#2196F3", "#FF9800", "#9C27B0"])

    # Add value labels on top of bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height + 2, f"{height:.2f}",
                ha='center', va='bottom', fontsize=10)

    # Axis labels and title
    ax.set_ylabel('Encryption operations per second', fontsize=12)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(devices, rotation=15, fontsize=10)
    ax.set_title('Raspberry Pi Homomorphic Encryption Performance', fontsize=14, fontweight='bold')
    ax.grid(True, axis='y', linestyle='--', alpha=0.6)

    # Improve tick size
    ax.tick_params(axis='both', which='major', labelsize=10)

    # Save and show
    plt.tight_layout()
    plt.savefig(output_file, bbox_inches='tight')
    print(f"Plot saved as {output_file}")

def main():
    # Load the JSON data
    with open('experiment_results.json', 'r') as file:
        data = json.load(file)

    # Plot the data
    plot_malicious_devices(data["results_devices"])
    plot_malicious_evaluators(data["results_evaluators"])
    plot_malicious_devices_error(data["results_devices"])
    plot_malicious_evaluators_error(data["results_evaluators"])
    
    with open("performance_results.json", 'r') as file:
        performance_data = json.load(file)
        
    plot_raspberry_pi_performance(performance_data)
    
if __name__ == "__main__":
    main()