/**********************************
 * FILE NAME: MP2Node.cpp
 *
 * DESCRIPTION: MP2Node class definition (Revised 2020)
 *
 * MP2 Starter template version
 **********************************/
#include "MP2Node.h"

constexpr int MP2Node::TX_TIMEOUT;
constexpr int MP2Node::STABILIZE_TRANS_ID;

/**
 * constructor
 */
MP2Node::MP2Node(Member *memberNode, Params *par, EmulNet * emulNet, Log * log, Address * address) {
	this->memberNode = memberNode;
	this->par = par;
	this->emulNet = emulNet;
	this->log = log;
	ht = new HashTable();
	this->memberNode->addr = *address;
	this->delimiter = "::";
}

/**
 * Destructor
 */
MP2Node::~MP2Node() {
	delete ht;
}

/**
* FUNCTION NAME: updateRing
*
* DESCRIPTION: This function does the following:
*                 1) Gets the current membership list from the Membership Protocol (MP1Node)
*                    The membership list is returned as a vector of Nodes. See Node class in Node.h
*                 2) Constructs the ring based on the membership list
*                 3) Calls the Stabilization Protocol
*/
void MP2Node::updateRing() {
	vector<Node> rawList = getMembershipList();
	vector<Node> curMemList;
	set<string> seen;

	auto addUnique = [&](const Node& node) {
		string addrStr = node.nodeAddress.getAddress();
		if (seen.insert(addrStr).second) {
			curMemList.push_back(node);
		}
	};

	for (const Node& node : rawList) {
		addUnique(node);
	}
	addUnique(Node(memberNode->addr));

	sort(curMemList.begin(), curMemList.end(), [](const Node& a, const Node& b) {
		if (a.nodeHashCode != b.nodeHashCode) {
			return a.nodeHashCode < b.nodeHashCode;
		}
		return a.nodeAddress.getAddress() < b.nodeAddress.getAddress();
	});

	if (hasRingChanged(curMemList)) {
		this->ring = curMemList;
		if (!store.empty()) {
			stabilizationProtocol();
		}
	}
}

/**
* FUNCTION NAME: getMembershipList
*
* DESCRIPTION: This function goes through the membership list from the Membership protocol/MP1 and
*                 i) generates the hash code for each member
*                 ii) populates the ring member in MP2Node class
*                 It returns a vector of Nodes. Each element in the vector contain the following fields:
*                 a) Address of the node
*                 b) Hash code obtained by consistent hashing of the Address
*/
vector<Node> MP2Node::getMembershipList() {
	unsigned int i;
	vector<Node> curMemList;
	for ( i = 0 ; i < this->memberNode->memberList.size(); i++ ) {
		Address addressOfThisMember;
		int id = this->memberNode->memberList.at(i).getid();
		short port = this->memberNode->memberList.at(i).getport();
		memcpy(&addressOfThisMember.addr[0], &id, sizeof(int));
		memcpy(&addressOfThisMember.addr[4], &port, sizeof(short));
		curMemList.emplace_back(Node(addressOfThisMember));
	}
	return curMemList;
}

/**
* FUNCTION NAME: hashFunction
*
* DESCRIPTION: This functions hashes the key and returns the position on the ring
*                 HASH FUNCTION USED FOR CONSISTENT HASHING
*
* RETURNS:
* size_t position on the ring
*/
size_t MP2Node::hashFunction(string key) {
	std::hash<string> hashFunc;
	size_t ret = hashFunc(key);
	return ret%RING_SIZE;
}

/**
* FUNCTION NAME: clientCreate
*
* DESCRIPTION: client side CREATE API
*                 The function does the following:
*                 1) Constructs the message
*                 2) Finds the replicas of this key
*                 3) Sends a message to the replica
*/
void MP2Node::clientCreate(string key, string value) {
	int transID = ++g_transID;
	vector<Node> replicas = findNodes(key);
	Transaction tx{transID, CREATE, key, value, par->getcurrtime(), 0, 0, "", 0, false};
	if (replicas.size() < 3) {
		logCoordinatorResult(tx, false);
		return;
	}
	ReplicaType roles[3] = {PRIMARY, SECONDARY, TERTIARY};
	for (int i = 0; i < 3; ++i) {
		Message msg(transID, memberNode->addr, CREATE, key, value, roles[i]);
		sendMessage(replicas[i].getAddress(), msg);
	}
	activeTransactions[transID] = tx;
}

/**
* FUNCTION NAME: clientRead
*
* DESCRIPTION: client side READ API
*                 The function does the following:
*                 1) Constructs the message
*                 2) Finds the replicas of this key
*                 3) Sends a message to the replica
*/
void MP2Node::clientRead(string key){
	int transID = ++g_transID;
	vector<Node> replicas = findNodes(key);
	Transaction tx{transID, READ, key, "", par->getcurrtime(), 0, 0, "", 0, false};
	if (replicas.size() < 3) {
		logCoordinatorResult(tx, false);
		return;
	}
	for (int i = 0; i < 3; ++i) {
		Message msg(transID, memberNode->addr, READ, key);
		sendMessage(replicas[i].getAddress(), msg);
	}
	activeTransactions[transID] = tx;
}

/**
* FUNCTION NAME: clientUpdate
*
* DESCRIPTION: client side UPDATE API
*                 The function does the following:
*                 1) Constructs the message
*                 2) Finds the replicas of this key
*                 3) Sends a message to the replica
*/
void MP2Node::clientUpdate(string key, string value){
	int transID = ++g_transID;
	vector<Node> replicas = findNodes(key);
	Transaction tx{transID, UPDATE, key, value, par->getcurrtime(), 0, 0, "", 0, false};
	if (replicas.size() < 3) {
		logCoordinatorResult(tx, false);
		return;
	}
	ReplicaType roles[3] = {PRIMARY, SECONDARY, TERTIARY};
	for (int i = 0; i < 3; ++i) {
		Message msg(transID, memberNode->addr, UPDATE, key, value, roles[i]);
		sendMessage(replicas[i].getAddress(), msg);
	}
	activeTransactions[transID] = tx;
}

/**
* FUNCTION NAME: clientDelete
*
* DESCRIPTION: client side DELETE API
*                 The function does the following:
*                 1) Constructs the message
*                 2) Finds the replicas of this key
*                 3) Sends a message to the replica
*/
void MP2Node::clientDelete(string key){
	int transID = ++g_transID;
	vector<Node> replicas = findNodes(key);
	Transaction tx{transID, DELETE, key, "", par->getcurrtime(), 0, 0, "", 0, false};
	if (replicas.size() < 3) {
		logCoordinatorResult(tx, false);
		return;
	}
	for (int i = 0; i < 3; ++i) {
		Message msg(transID, memberNode->addr, DELETE, key);
		sendMessage(replicas[i].getAddress(), msg);
	}
	activeTransactions[transID] = tx;
}

/**
* FUNCTION NAME: createKeyValue
*
* DESCRIPTION: Server side CREATE API
*                    The function does the following:
*                    1) Inserts key value into the local hash table
*                    2) Return true or false based on success or failure
*/
bool MP2Node::createKeyValue(string key, string value, ReplicaType replica) {
	store[key] = {value, par->getcurrtime(), replica};
	return true;
}

/**
* FUNCTION NAME: readKey
*
* DESCRIPTION: Server side READ API
*                 This function does the following:
*                 1) Read key from local hash table
*                 2) Return value
*/
string MP2Node::readKey(string key) {
	auto it = store.find(key);
	if (it == store.end()) {
		return "";
	}
	return Entry(it->second.value, it->second.timestamp, it->second.replica).convertToString();
}

/**
* FUNCTION NAME: updateKeyValue
*
* DESCRIPTION: Server side UPDATE API
*                 This function does the following:
*                 1) Update the key to the new value in the local hash table
*                 2) Return true or false based on success or failure
*/
bool MP2Node::updateKeyValue(string key, string value, ReplicaType replica) {
	auto it = store.find(key);
	if (it == store.end()) {
		return false;
	}
	it->second.value = value;
	it->second.timestamp = par->getcurrtime();
	it->second.replica = replica;
	return true;
}

/**
* FUNCTION NAME: deleteKey
*
* DESCRIPTION: Server side DELETE API
*                 This function does the following:
*                 1) Delete the key from the local hash table
*                 2) Return true or false based on success or failure
*/
bool MP2Node::deletekey(string key) {
	return store.erase(key) > 0;
}

bool MP2Node::isSameNode(const Node& a, const Node& b) const {
	return a.nodeAddress == b.nodeAddress;
}

bool MP2Node::hasRingChanged(const vector<Node>& nextRing) const {
	if (ring.size() != nextRing.size()) {
		return true;
	}
	for (size_t i = 0; i < ring.size(); ++i) {
		if (!isSameNode(ring[i], nextRing[i])) {
			return true;
		}
	}
	return false;
}

void MP2Node::upsertReplica(const string& key, const string& value, int timestamp, ReplicaType replica) {
	auto it = store.find(key);
	if (it == store.end()) {
		store[key] = {value, timestamp, replica};
		return;
	}
	if (timestamp >= it->second.timestamp) {
		it->second.value = value;
		it->second.timestamp = timestamp;
	}
	it->second.replica = replica;
}

void MP2Node::sendMessage(Address* toAddr, Message& msg) {
	emulNet->ENsend(&memberNode->addr, toAddr, msg.toString());
}

void MP2Node::logCoordinatorResult(const Transaction& tx, bool success) {
	switch (tx.type) {
		case CREATE:
			if (success) {
				log->logCreateSuccess(&memberNode->addr, true, tx.transID, tx.key, tx.value);
			} else {
				log->logCreateFail(&memberNode->addr, true, tx.transID, tx.key, tx.value);
			}
			break;
		case READ:
			if (success) {
				log->logReadSuccess(&memberNode->addr, true, tx.transID, tx.key, tx.bestValue);
			} else {
				log->logReadFail(&memberNode->addr, true, tx.transID, tx.key);
			}
			break;
		case UPDATE:
			if (success) {
				log->logUpdateSuccess(&memberNode->addr, true, tx.transID, tx.key, tx.value);
			} else {
				log->logUpdateFail(&memberNode->addr, true, tx.transID, tx.key, tx.value);
			}
			break;
		case DELETE:
			if (success) {
				log->logDeleteSuccess(&memberNode->addr, true, tx.transID, tx.key);
			} else {
				log->logDeleteFail(&memberNode->addr, true, tx.transID, tx.key);
			}
			break;
		default:
			break;
	}
}

/**
* FUNCTION NAME: checkMessages
*
* DESCRIPTION: This function is the message handler of this node.
*                 This function does the following:
*                 1) Pops messages from the queue
*                 2) Handles the messages according to message types
*/
void MP2Node::checkMessages() {
	char * data;
	int size;

	while ( !memberNode->mp2q.empty() ) {
		data = (char *)memberNode->mp2q.front().elt;
		size = memberNode->mp2q.front().size;
		memberNode->mp2q.pop();

		string message(data, data + size);
		free(data);

		Message msg(message);
		switch (msg.type) {
			case CREATE:
				if (msg.transID == STABILIZE_TRANS_ID) {
					Entry entry(msg.value);
					upsertReplica(msg.key, entry.value, entry.timestamp, msg.replica);
				} else {
					bool ok = createKeyValue(msg.key, msg.value, msg.replica);
					if (ok) {
						log->logCreateSuccess(&memberNode->addr, false, msg.transID, msg.key, msg.value);
					} else {
						log->logCreateFail(&memberNode->addr, false, msg.transID, msg.key, msg.value);
					}
					Message reply(msg.transID, memberNode->addr, REPLY, ok);
					sendMessage(&msg.fromAddr, reply);
				}
				break;

			case READ: {
				string encoded = readKey(msg.key);
				if (!encoded.empty()) {
					Entry entry(encoded);
					log->logReadSuccess(&memberNode->addr, false, msg.transID, msg.key, entry.value);
				} else {
					log->logReadFail(&memberNode->addr, false, msg.transID, msg.key);
				}
				Message reply(msg.transID, memberNode->addr, encoded);
				sendMessage(&msg.fromAddr, reply);
				break;
			}

			case UPDATE: {
				bool ok = updateKeyValue(msg.key, msg.value, msg.replica);
				if (ok) {
					log->logUpdateSuccess(&memberNode->addr, false, msg.transID, msg.key, msg.value);
				} else {
					log->logUpdateFail(&memberNode->addr, false, msg.transID, msg.key, msg.value);
				}
				Message reply(msg.transID, memberNode->addr, REPLY, ok);
				sendMessage(&msg.fromAddr, reply);
				break;
			}

			case DELETE: {
				bool ok = deletekey(msg.key);
				if (ok) {
					log->logDeleteSuccess(&memberNode->addr, false, msg.transID, msg.key);
				} else {
					log->logDeleteFail(&memberNode->addr, false, msg.transID, msg.key);
				}
				Message reply(msg.transID, memberNode->addr, REPLY, ok);
				sendMessage(&msg.fromAddr, reply);
				break;
			}

			case REPLY: {
				auto it = activeTransactions.find(msg.transID);
				if (it != activeTransactions.end()) {
					Transaction& tx = it->second;
					if (msg.success) {
						tx.successCount++;
					} else {
						tx.failCount++;
					}
					if (tx.successCount >= 2) {
						logCoordinatorResult(tx, true);
						activeTransactions.erase(it);
					} else if (tx.failCount >= 2) {
						logCoordinatorResult(tx, false);
						activeTransactions.erase(it);
					}
				}
				break;
			}

			case READREPLY: {
				auto it = activeTransactions.find(msg.transID);
				if (it != activeTransactions.end()) {
					Transaction& tx = it->second;
					if (msg.value.empty()) {
						tx.failCount++;
					} else {
						Entry entry(msg.value);
						tx.successCount++;
						if (!tx.hasValidRead || entry.timestamp >= tx.bestTimestamp) {
							tx.bestValue = entry.value;
							tx.bestTimestamp = entry.timestamp;
							tx.hasValidRead = true;
						}
					}
					if (tx.successCount >= 2) {
						logCoordinatorResult(tx, true);
						activeTransactions.erase(it);
					} else if (tx.failCount >= 2) {
						logCoordinatorResult(tx, false);
						activeTransactions.erase(it);
					}
				}
				break;
			}
		}
	}

	int now = par->getcurrtime();
	for (auto it = activeTransactions.begin(); it != activeTransactions.end(); ) {
		if (now - it->second.startTime >= TX_TIMEOUT) {
			logCoordinatorResult(it->second, false);
			it = activeTransactions.erase(it);
		} else {
			++it;
		}
	}
}

/**
* FUNCTION NAME: findNodes
*
* DESCRIPTION: Find the replicas of the given keyfunction
*                 This function is responsible for finding the replicas of a key
*/
vector<Node> MP2Node::findNodes(string key) {
	size_t pos = hashFunction(key);
	vector<Node> addr_vec;
	if (ring.size() >= 3) {
		// if pos <= min || pos > max, the leader is the min
		if (pos <= ring.at(0).getHashCode() || pos > ring.at(ring.size()-1).getHashCode()) {
			addr_vec.emplace_back(ring.at(0));
			addr_vec.emplace_back(ring.at(1));
			addr_vec.emplace_back(ring.at(2));
		}
		else {
			// go through the ring until pos <= node
			for (int i=1; i < (int)ring.size(); i++){
				Node addr = ring.at(i);
				if (pos <= addr.getHashCode()) {
					addr_vec.emplace_back(addr);
					addr_vec.emplace_back(ring.at((i+1)%ring.size()));
					addr_vec.emplace_back(ring.at((i+2)%ring.size()));
					break;
				}
			}
		}
	}
	return addr_vec;
}

/**
 * FUNCTION NAME: recvLoop
 *
 * DESCRIPTION: Receive messages from EmulNet and push into the queue (mp2q)
 */
bool MP2Node::recvLoop() {
	if ( memberNode->bFailed ) {
		return false;
	}
	else {
		return emulNet->ENrecv(&(memberNode->addr), this->enqueueWrapper, NULL, 1, &(memberNode->mp2q));
	}
}

/**
 * FUNCTION NAME: enqueueWrapper
 *
 * DESCRIPTION: Enqueue the message from Emulnet into the queue of MP2Node
 */
int MP2Node::enqueueWrapper(void *env, char *buff, int size) {
	Queue q;
	return q.enqueue((queue<q_elt> *)env, (void *)buff, size);
}

/**
* FUNCTION NAME: stabilizationProtocol
*
* DESCRIPTION: This runs the stabilization protocol in case of Node joins and leaves
*                 It ensures that there always 3 copies of all keys in the DHT at all times
*                 The function does the following:
*                1) Ensures that there are three "CORRECT" replicas of all the keys in spite of failures and joins
*                Note:- "CORRECT" replicas implies that every key is replicated in its two neighboring nodes in the ring
*/
void MP2Node::stabilizationProtocol() {
	if (ring.size() < 3) {
		return;
	}

	string selfAddr = memberNode->addr.getAddress();
	for (auto& kv : store) {
		vector<Node> owners = findNodes(kv.first);
		if (owners.size() < 3 || owners[0].getAddress()->getAddress() != selfAddr) {
			continue;
		}
		kv.second.replica = PRIMARY;
		ReplicaType targets[2] = {SECONDARY, TERTIARY};
		for (int i = 0; i < 2; ++i) {
			string serialized = Entry(kv.second.value, kv.second.timestamp, targets[i]).convertToString();
			Message msg(STABILIZE_TRANS_ID, memberNode->addr, CREATE, kv.first, serialized, targets[i]);
			sendMessage(owners[i + 1].getAddress(), msg);
		}
	}
}
