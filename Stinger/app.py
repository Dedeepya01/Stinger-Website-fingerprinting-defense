from flask import Flask, render_template, jsonify, request
import random

app = Flask(__name__)

class StingerSimulator:
    def __init__(self):
        self.total_packets = 0
        self.dummy_packets = 0

    def get_simulation_data(self, defense_active):
        # 1. Base Original Traffic
        original = [1] + [random.choice([1, -1, -1]) for _ in range(14)]
        iat_base = [random.uniform(0.01, 0.015) for _ in range(4)]
        
        if not defense_active:
            return {
                "original": original, "poisoned": original,
                "overhead": 0, "iat_base": iat_base, "iat_jittered": iat_base,
                "info_loss": 0, "status": "Bypassed"
            }

        # 2. Algorithm 1: Sequence Poisoning (If Active)
        poisoned = list(original)
        injections = random.randint(2, 4)
        for _ in range(injections):
            poisoned.insert(random.randint(0, 5), 1) 
        
        self.total_packets += len(poisoned)
        self.dummy_packets += injections
        
        # 3. Algorithm 2: IAT Jittering (If Active)
        iat_jittered = [t + random.uniform(0.01, 0.03) for t in iat_base]

        return {
            "original": original,
            "poisoned": poisoned[:15],
            "overhead": round((self.dummy_packets / self.total_packets) * 100, 1),
            "iat_base": iat_base,
            "iat_jittered": iat_jittered,
            "info_loss": random.randint(82, 95),
            "status": "Active"
        }

sim = StingerSimulator()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stats')
def stats():
    # Get toggle state from query string
    active = request.args.get('active', 'true') == 'true'
    return jsonify(sim.get_simulation_data(active))

if __name__ == '__main__':
    app.run(debug=True)