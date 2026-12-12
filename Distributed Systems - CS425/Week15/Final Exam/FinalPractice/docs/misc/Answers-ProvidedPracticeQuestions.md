# Answers to Provided Practice Questions

## Question 1
### Definitions:
Ricart-Agrawala: In a traditional ricart-agrawala algorithm, a process that wants the critical section it multicasts a request to all other processes asking to enter and waits for a reply from all other processes before entering the critical section. 
While another process arrives at a process which is holding the critical section, the CS holding process decides to either queue the other proces sor send back reply.
When the process enters the critical section it freezes its timestmap. When another proces arrives it compares that frozen timestampt against the timestamp of the other process.
**In this question, instead of using the frozen timestamp, the process uses it's current timestamp to compare against the timestamp of the other process and determine if the other process should be queued or replied to.**

**Safety:**
