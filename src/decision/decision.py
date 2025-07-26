import random

def choose_action(ev_dict, temperature=0.1):
    """
    Chooses an action based on the EV, with a certain degree of randomness.
    """
    sorted_ev = sorted(ev_dict.items(), key=lambda x: x[1], reverse=True)
    best, second = sorted_ev[0], sorted_ev[1]
    if random.random() < temperature:
        return second[0]
    return best[0]
