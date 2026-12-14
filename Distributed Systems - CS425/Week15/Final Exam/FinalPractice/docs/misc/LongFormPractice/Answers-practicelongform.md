Q5 - Part 1
No conflicts t=1 through t=4

1.
p0 = (1, 0, 0)
p1 = (0, 0, 0)
p2 = (0, 0, 0)

2.
p0 = (2, 0, 0)
p1 = (0, 0, 0)
p2 = (0, 0, 0)

3.
p1 receives m1:
p0 = (2, 0, 0)
p1 = (2, 1, 0)
p2 = (0, 0, 0)

p1 performs local step:
p0 = (2, 0, 0)
p1 = (2, 2, 0)
p2 = (0, 0, 0)

4.
p1 sends m2 to p2:
p0 = (2, 0 0)
p1 = (2, 3, 0)
p2 = (0, 0, 0)

5.
p2 receives m2:
p0 = (2, 0, 0)
p1 = (2, 3, 0)
p2 = (2, 3, 1)

p2 sends message to p0:
p0 = (2, 0, 0)
p1 = (2, 3, 0)
p2 = (2, 3, 2)

6.
p0 receives m3:
p0 = (3, 3, 2)
p1 = (2, 3, 0)
p2 = (2, 3, 2)


q32:
1024 points on chord ring w/ nodes 0, 1, 2, 5, 12, 29, 70, 169, 408, 985

the finger table of 70:
i = 0 = (70 + 2^0) = 71 = 169
i = 1 = (70 + 2^1) = 72 = 169
i = 2 = (70 + 2^2) = 74 = 169
i = 3 = (70 + 2^3) = 78 = 169
i = 4 = (70 + 2^4) = 86 = 169
i = 5 = (70 + 2^5) = 102 = 169
i = 6 = (70 + 2^6) = 134 = 169
i = 7 = (70 + 2^7) = 198 = 408
i = 8 = (70 + 2^8) = 326 = 408
i = 9 = (70 + 2^9) = 582 = 985

Routing request for key 500 starting at node 70:
node 70 checks its successor to be 169. 500 is not between 70 and 169, with no other nodes to route too, so so 70 checks its finger table. -->
closest node without going over 500 is 408 -->
They key gets routed to node 408 -->  
node 408 checks its successor to be 985. 500 is between 408 and 985, so it routes the key to node 985. -->
node 985 owns key 500 and the trace is complete
