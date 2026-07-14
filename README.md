# HE-anonymizer

This repository contains a project to anonimize sensor data collected over a region by employing Homomorphic Encryption (HE).

## Key idea

The idea for this project is to allow for sensitive sensor data (such as temperature, humidity, acceleration, sound meter) to be collected from individuals without violating their privacy.
To accomplish this, the architecture was divided into 4 main components: a central server, coordinators, evaluators and the devices.

* Central Server: The Central Server organizes the anonimization process with the Coordinators, receives the anonimized data from the Evaluators and performs calculations on it.
* Coordinators: Responsible for communicating with the Central Server to coordinate the encryption parameters. The Coordinators receive connection requests from the Evaluators and divide them into groups.
* Evaluators: They receive the encrypted data from the devices, sum all the values received for each type of sensor and periodically forward the results to the Central Server.
* Devices: Communicate with the Central Server to receive the address of a Coordinator, and use it to be assigned to a specific Evaluator. Afterwards, Devices collect their sensor data and periodically send it to their assigned Evaluator.

The data sent by the devices to the Evaluators is homomorphically encrypted and can only be decrypted by the Central Server.
However, the Evaluators are able to anonimize the received values by calculating their average, preventing sensitive data from users from being obtained.
When the Central Server receives the anonimized data, it can decrypt and use the obtained value.

## Robustness

The architecture used by this project is susceptible to attacks caused by malicious devices or by malicious evaluators.
As such, a filtering mechanism was implemented to discard values received that are too different from the average.
This defensive strategy was tested, and the obtained results can be found in `/graphs`.

## Performance

The performance of the used HE library was tested on multiple Raspberry Pi devices, with the following results obtained, measured in Operations per Second (OP/S):

* Raspberry Pi 3: 23.94 OP/S
* Raspberry Pi 4: 61.94 OP/S
* Raspberry Pi 5: 109.15 OP/S
* Raspberry Pi Zero 2 W: 20.35 OP/S

## Usage

### Clone the repository

```console
git clone https://github.com/RafaelDiasCampos/HE-anonymizer.git && cd HE-anonymizer
```
### Install the requirements

```console
pip install asyncio numpy tenseal
```

### Run the experiments

```console
python experiments.py
```

Or, alternatively, manually spawn the components in `/components`.
