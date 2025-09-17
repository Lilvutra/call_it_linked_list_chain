# Proof of work simplified block structure
# The algorithm for checking if a block is valid:
# 1. Check if the previous block referenced by the block exists and is valid
# 2. Check if the timestamp of the block is greater than that of the previous block 
# 3. Check if the PoW is valid
# 4. Let S[0] be the state at the end od the previous block
# 5. Suppose TX is the block's transaction list with
# n transactions. For all i in 0...n-1, set S[i+1] = process_transaction(S[i], TX[i])
#   If any transaction is invalid, return false
# 6. Return true, and register S[n] as the state at the end of this block

import hashlib
import time 
import json

from flask import Flask, request
import requests

class Block:
    def __init__(self, index, previous_hash, timestamp, transactions, hash, nonce):
        self.index = index
        self.previous_hash = previous_hash
        self.timestamp = timestamp
        self.transactions = transactions
        self.hash = hash
        self.nonce = nonce # a counter used to make sure each transaction can only be processed once

    def compute_hash(self):
       # compute the SHA-256 hash of the block's contents
        block_string = json.dumps(self.__dict__, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
        
class Blockchain:
    difficulty = 2 # number of leading zeros required in the hash
    
    def __init__(self):
        self.chain = []
        self.chain = []
    
    def create_genesis_block(self):
        genesis_block = Block(0, "0", time.time(), "Genesis Block", "", 0)
        self.chain.append(genesis_block)
        return genesis_block

    def get_last_block(self):
        return self.chain[-1]
    
    def add_block(self, block, proof):
        # check if the previous hash matches and the proof is valid
        # also check if the block's hash is valid
        previous_hash = self.get_last_block.hash

        if block.previous_hash != self.get_last_block().hash:
            return False
        if not self.is_valid_proof(block, proof):
            return False
        
        block.hash = proof
        self.chain.append(block)
        return True
    
    def proof_of_work(self, block):
        # Test different nonce values to find a valid hash
        block.nonce = 0
        
        computed_hash = block.compute_hash()
        while not computed_hash.startswith('0' * Blockchain.difficulty):
            block.nonce += 1
            computed_hash = block.compute_hash()

        return block.nonce
    
    def add_new_transaction(self, transaction):
        self.unconfirmed_transactions.append(transaction)
        
    
    def is_valid_proof(self, block, block_hash):
        # Check if block_hash is valid hash of block and satisfies the difficulty criteria
        return (block_hash.startswith('0' * Blockchain.difficulty) and
                block_hash == block.compute_hash())
    
    def check_chain_validity(self, chain):
        result = True 
        previous_hash = "0"
        
        for block in chain:
            block_hash = block.hash
            # remove the hash field to recompute the hash again
            # using `compute_hash` method.
            delattr(block, "hash")
            
            if not self.is_valid_proof(block, block_hash) or previous_hash != block.previous_hash:
                result = False
                break
            
            block.hash, previous_hash = block_hash, block_hash

        return result
    
    def mine(self):
        # add pending transactions to the blockchain by adding them to the next block
        if not self.unconfirmed_transactions:
            return False
        
        last_block = self.get_last_block()
        new_block = Block(index=last_block.index + 1,
                          previous_hash=last_block.hash,
                          timestamp=time.time(),
                          transactions=self.unconfirmed_transactions,
                          hash="",
                          nonce=last_block.nonce + 1)
        
        proof = self.proof_of_work(new_block)
        self.add_block(new_block, proof)
        
        self.unconfirmed_transactions = []
        return True

app = Flask(__name__)
blockchain = Blockchain()
blockchain.create_genesis_block()


peers = set() # set of peer node addresses

# Endpoint to add a new transaction
@app.route('/new_transaction', methods=['POST'])
def new_transaction():
    tx_data = request.get_json()
    required_fields = ["author", "content"]
    
    for field in required_fields:
        if not tx_data.get(field):
            return "Invalid transaction data", 404
    
    tx_data["timestamp"] = time.time()
    
    blockchain.add_new_transaction(tx_data)
    
    return "Success", 201
 
# Endpoint to return the node copy of the chain
@app.route('/chain', methods=['GET'])
def get_chain():
    chain_data = []
    for block in blockchain.chain:
        chain_data.append(block.__dict__)
    return json.dumps({"length": len(chain_data),
                       "chain": chain_data})

# Endpoint to request the node to mine the unconfirmed transactions
@app.route('/mine', methods=['GET'])
def mine_unconfirmed_transactions():
    result = blockchain.mine()
    if not result:
        return "No transactions to mine"
    else:
        #check the longest chain among peers 
        chain_length = len(blockchain.chain)
        consensus()
        
        if chain_length == len(blockchain.chain):
            # announce the new block to the network
            announce_new_block(blockchain.get_last_block())
        return "Block #{} is mined.".format(blockchain.get_last_block().index)

# Endpoint to add new peers to the network
@app.route('/register_node', methods=['POST'])
def register_new_peers():
    node_address = request.get_json()["node_address"]
    if not node_address:
        return "Invalid data", 400
    
    peers.add(node_address)
    
    return get_chain()
    
def register_with_existing_node(node_address):
    # Register with the existing node and sync the chain
    global blockchain
    data = {"node_address": request.host_url}
    headers = {'Content-Type': "application/json"}
    
    response = requests.post(node_address + "/register_node",
                             data=json.dumps(data), headers=headers)
    
    if response.status_code == 200:
        global peers
        peers.update(response.json()["peers"])
        # synchronize the chain
        chain_data = response.json()["chain"]
        blockchain = create_chain_from_dump(chain_data)
        return True
    else:
        return False
   
    

















































