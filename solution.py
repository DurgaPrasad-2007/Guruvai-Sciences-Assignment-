"""
Data Structures & Systems Design Assignment
Complete Working Solution with All Test Cases

Problem 1: LRU Cache Implementation
Problem 2: Event Scheduler (Sweep Line Algorithm)

To run: python solution.py
"""

# ============================================================================
# PROBLEM 1: LRU CACHE IMPLEMENTATION
# ============================================================================


class Node:
    """Node in doubly linked list for LRU Cache"""
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:
    """
    O(1) LRU Cache Implementation using HashMap + Doubly Linked List

    Time Complexity:
    - get(key): O(1)
    - put(key, value): O(1)

    Space Complexity: O(capacity)

    How it works:
    - HEAD <---> [Most Recent] ... [Least Recent] <---> TAIL
    - HashMap provides O(1) key lookup
    - Doubly Linked List maintains access order
    - When full, remove node before tail (least recently used)
    """

    def __init__(self, capacity):
        """Initialize LRU cache with given capacity"""
        if capacity <= 0:
            raise ValueError("Capacity must be positive")

        self.capacity = capacity
        self.cache = {}  # HashMap: key -> Node

        # Dummy nodes simplify edge cases
        self.head = Node(0, 0)  # Sentinel before most recent
        self.tail = Node(0, 0)  # Sentinel after least recent

        self.head.next = self.tail
        self.tail.prev = self.head

    def _add_to_head(self, node):
        """Add node right after head (most recently used position)"""
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node

    def _remove_node(self, node):
        """Remove node from linked list"""
        prev_node = node.prev
        next_node = node.next
        prev_node.next = next_node
        next_node.prev = prev_node

    def get(self, key):
        """
        Get value for key and mark it as recently used.

        Returns:
            value if key exists, -1 otherwise

        Time: O(1) - HashMap lookup + pointer manipulation
        """
        if key not in self.cache:
            return -1

        node = self.cache[key]
        self._remove_node(node)      # Remove from current position
        self._add_to_head(node)      # Move to head (most recent)
        return node.value

    def put(self, key, value):
        """
        Add or update key-value pair.

        If cache is at capacity, evicts least recently used item.

        Time: O(1) - HashMap operations + pointer manipulation
        """
        if key in self.cache:
            # UPDATE EXISTING KEY
            node = self.cache[key]
            node.value = value
            self._remove_node(node)
            self._add_to_head(node)
        else:
            # ADD NEW KEY
            if len(self.cache) == self.capacity:
                # CACHE IS FULL - evict LRU
                lru_node = self.tail.prev  # Node right before tail
                self._remove_node(lru_node)
                del self.cache[lru_node.key]

            # Create and add new node
            new_node = Node(key, value)
            self.cache[key] = new_node
            self._add_to_head(new_node)

    def __repr__(self):
        """Debug representation of cache state"""
        items = []
        current = self.head.next
        while current != self.tail:
            items.append(f"{current.key}:{current.value}")
            current = current.next
        return f"LRUCache(capacity={self.capacity}, items=[{', '.join(items)}])"


# ============================================================================
# PROBLEM 2: EVENT SCHEDULER (SWEEP LINE ALGORITHM)
# ============================================================================


def can_attend_all(events):
    """
    Check if a person can attend all events without overlaps.

    Algorithm:
    1. Sort events by start time
    2. Check if any event starts before previous one ends
    3. Adjacent events (end=next_start) are allowed (not overlaps)

    Time: O(n log n) - dominated by sorting
    Space: O(1) - excluding sort space, no extra structures

    Args:
        events: List of tuples (start, end)

    Returns:
        True if no overlaps, False otherwise
    """
    if not events or len(events) <= 1:
        return True

    # Sort events by start time
    events_sorted = sorted(events)

    # Check consecutive events for overlap
    for i in range(len(events_sorted) - 1):
        current_end = events_sorted[i][1]
        next_start = events_sorted[i + 1][0]

        # Overlap if current event ends AFTER next starts
        # Note: current_end == next_start is OK (no overlap)
        if current_end > next_start:
            return False

    return True


def min_rooms_required(events):
    """
    Find minimum meeting rooms required using SWEEP LINE ALGORITHM.

    How it works (Sweep Line Algorithm):
    1. Convert each event into two time points: START and END
    2. Sort all time points by time
       - If times are equal, process END before START (for adjacency)
       - This ensures adjacent meetings don't need separate rooms
    3. Sweep through the sorted timeline
       - On START: increment current room count
       - On END: decrement current room count
    4. Track maximum rooms in use at any moment = answer

    Why it works:
    - Instead of checking all pairs of events (O(n²))
    - We sweep through timeline once (O(n log n))
    - Maximum concurrent events = minimum rooms needed

    Time: O(n log n) - sorting 2n time points
    Space: O(n) - for storing time_points array of 2n elements

    Args:
        events: List of tuples (start, end)

    Returns:
        Minimum number of rooms needed
    """
    if not events:
        return 0

    # Step 1: Create events for each start and end time
    time_points = []
    for start, end in events:
        time_points.append((start, 'START'))  # +1 room
        time_points.append((end, 'END'))      # -1 room

    # Step 2: Sort time points
    # Primary sort: by time (first element of tuple)
    # Secondary sort: by type
    #   - 'END' comes before 'START' at same time
    #   - This is because x[1] == 'START' returns False for END, True for START
    #   - False (0) < True (1), so END sorts before START
    time_points.sort(key=lambda x: (x[0], x[1] == 'START'))

    # Step 3 & 4: Sweep through timeline
    max_rooms = 0
    current_rooms = 0

    for time, event_type in time_points:
        if event_type == 'START':
            current_rooms += 1
            max_rooms = max(max_rooms, current_rooms)
        else:  # END
            current_rooms -= 1

    return max_rooms


def assign_room_numbers(events):
    """
    Assign specific room names to each event.

    Strategy:
    - Sort events by start time (with original indices)
    - Use min-heap to track available rooms and when they free up
    - Greedily assign rooms, reusing freed rooms when possible
    - Map room numbers to letters (A, B, C, ...)

    Time: O(n log n) - sorting + heap operations
    Space: O(n) - heap and assignment dictionary

    Args:
        events: List of tuples (start, end)

    Returns:
        Dictionary mapping event index -> room name
    """
    if not events:
        return {}

    import heapq

    # Add original indices to track which event gets which room
    events_with_idx = [(start, end, idx) for idx, (start, end) in enumerate(events)]
    events_with_idx.sort()  # Sort by start time

    # Min heap: (end_time, room_number)
    # Tracks which rooms are available and when they become free
    available_rooms = []
    room_assignment = {}
    next_room_number = 0

    for start, end, original_idx in events_with_idx:
        # Check if any room became available before this event starts
        if available_rooms and available_rooms[0][0] <= start:
            # Yes! Reuse the room
            _, room_number = heapq.heappop(available_rooms)
        else:
            # No available room, need a new one
            room_number = next_room_number
            next_room_number += 1

        # Convert number to letter (0->A, 1->B, ... 25->Z, 26->AA, etc.)
        room_name = _number_to_room_letter(room_number)
        room_assignment[original_idx] = room_name

        # Mark this room as occupied until the event ends
        heapq.heappush(available_rooms, (end, room_number))

    return room_assignment


def _number_to_room_letter(n):
    """Convert number to room letter (0->A, 1->B, 26->AA)"""
    result = ""
    while n >= 0:
        result = chr(65 + (n % 26)) + result
        n = n // 26 - 1
    return "Room " + result


# ============================================================================
# TEST CASES
# ============================================================================


def test_lru_cache():
    """Test LRU Cache implementation"""
    print("\n" + "=" * 70)
    print("LRU CACHE TEST CASES")
    print("=" * 70)

    # Test 1: Basic operations
    print("\n[Test 1] Basic LRU operations (capacity=2)")
    cache = LRUCache(2)
    cache.put(1, 1)
    print(f"put(1, 1): {cache}")

    cache.put(2, 2)
    print(f"put(2, 2): {cache}")

    result = cache.get(1)
    print(f"get(1): {result}, cache state: {cache}")
    assert result == 1, "Expected get(1) to return 1"

    cache.put(3, 3)
    print(f"put(3, 3): {cache} [evicted key 2 (LRU)]")

    result = cache.get(2)
    print(f"get(2): {result} [key 2 was evicted]")
    assert result == -1, "Expected get(2) to return -1"

    cache.put(4, 4)
    print(f"put(4, 4): {cache} [evicted key 1 (LRU)]")

    result = cache.get(1)
    print(f"get(1): {result} [key 1 was evicted]")
    assert result == -1, "Expected get(1) to return -1"

    print("[PASS] Test 1 PASSED")

    # Test 2: Update existing key
    print("\n[Test 2] Update existing key (capacity=2)")
    cache2 = LRUCache(2)
    cache2.put(1, 'A')
    cache2.put(2, 'B')
    print(f"Initial: {cache2}")

    cache2.put(1, 'A_updated')
    print(f"After updating key 1: {cache2} [moved to head]")

    cache2.put(3, 'C')
    print(f"put(3, 'C'): {cache2} [should evict key 2, not 1]")

    result = cache2.get(2)
    print(f"get(2): {result} [evicted]")
    assert result == -1, "Key 2 should be evicted"

    result = cache2.get(1)
    print(f"get(1): {result} [still there]")
    assert result == 'A_updated', "Key 1 should still be there"

    print("[PASS] Test 2 PASSED")

    # Test 3: Capacity of 1
    print("\n[Test 3] Capacity of 1")
    cache3 = LRUCache(1)
    cache3.put(1, 'X')
    print(f"put(1, 'X'): {cache3}")

    cache3.put(2, 'Y')
    print(f"put(2, 'Y'): {cache3} [evicted key 1]")

    result = cache3.get(1)
    print(f"get(1): {result} [evicted]")
    assert result == -1, "Key 1 should be evicted"

    result = cache3.get(2)
    print(f"get(2): {result}")
    assert result == 'Y', "Key 2 should return Y"

    print("[PASS] Test 3 PASSED")

    # Test 4: Multiple get operations
    print("\n[Test 4] Multiple get operations")
    cache4 = LRUCache(3)
    cache4.put(1, 'A')
    cache4.put(2, 'B')
    cache4.put(3, 'C')
    print(f"Initial: {cache4}")

    cache4.get(1)
    print(f"After get(1): {cache4} [1 moved to head]")

    cache4.get(1)
    print(f"After get(1) again: {cache4} [1 still at head]")

    cache4.get(2)
    print(f"After get(2): {cache4} [2 moved to head, 1 second]")

    cache4.put(4, 'D')
    print(f"put(4, 'D'): {cache4} [should evict key 3 (least recent)]")

    result = cache4.get(3)
    print(f"get(3): {result} [should be evicted]")
    assert result == -1, "Key 3 should be evicted"

    print("[PASS] Test 4 PASSED")

    print("\n[SUCCESS] ALL LRU CACHE TESTS PASSED!")


def test_event_scheduler():
    """Test Event Scheduler implementation"""
    print("\n" + "=" * 70)
    print("EVENT SCHEDULER TEST CASES")
    print("=" * 70)

    # Test 1: Adjacent events (no overlap)
    print("\n[Test 1] Adjacent events (no overlap)")
    events1 = [(9, 10), (10, 11), (11, 12)]
    print(f"Events: {events1}")
    can_attend = can_attend_all(events1)
    rooms = min_rooms_required(events1)
    print(f"Can attend all: {can_attend} (expected: True)")
    print(f"Min rooms: {rooms} (expected: 1)")
    assert can_attend == True, "Should be able to attend all"
    assert rooms == 1, "Should need only 1 room"
    print("[PASS] Test 1 PASSED")

    # Test 2: Overlapping events
    print("\n[Test 2] Overlapping events")
    events2 = [(9, 10), (9, 11), (10, 12)]
    print(f"Events: {events2}")
    can_attend = can_attend_all(events2)
    rooms = min_rooms_required(events2)
    print(f"Can attend all: {can_attend} (expected: False)")
    print(f"Min rooms: {rooms} (expected: 2)")
    assert can_attend == False, "Should not be able to attend all"
    assert rooms == 2, "Should need 2 rooms"
    print("[PASS] Test 2 PASSED")

    # Test 3: Complex overlapping
    print("\n[Test 3] Complex overlapping")
    events3 = [(1, 3), (2, 4), (2, 5), (3, 6)]
    print(f"Events: {events3}")
    can_attend = can_attend_all(events3)
    rooms = min_rooms_required(events3)
    print(f"Can attend all: {can_attend} (expected: False)")
    print(f"Min rooms: {rooms} (expected: 3)")
    print("  At time 2-3: events (1,3), (2,4), (2,5) all overlap = 3 rooms")
    assert can_attend == False, "Should not be able to attend all"
    assert rooms == 3, "Should need 3 rooms"
    print("[PASS] Test 3 PASSED")

    # Test 4: No overlap
    print("\n[Test 4] No overlap - isolated events")
    events4 = [(1, 2), (4, 5), (6, 7)]
    print(f"Events: {events4}")
    can_attend = can_attend_all(events4)
    rooms = min_rooms_required(events4)
    print(f"Can attend all: {can_attend} (expected: True)")
    print(f"Min rooms: {rooms} (expected: 1)")
    assert can_attend == True, "Should be able to attend all"
    assert rooms == 1, "Should need 1 room"
    print("[PASS] Test 4 PASSED")

    # Test 5: Many overlapping
    print("\n[Test 5] Many overlapping events")
    events5 = [(1, 5), (2, 4), (3, 6), (4, 7), (5, 8)]
    print(f"Events: {events5}")
    can_attend = can_attend_all(events5)
    rooms = min_rooms_required(events5)
    print(f"Can attend all: {can_attend} (expected: False)")
    print(f"Min rooms: {rooms} (expected: 3)")
    print("  At time 3-4: events (1,5), (2,4), (3,6) all active = 3 rooms max")
    assert can_attend == False, "Should not be able to attend all"
    assert rooms == 3, "Should need 3 rooms"
    print("[PASS] Test 5 PASSED")

    # Test 6: Empty list
    print("\n[Test 6] Empty list")
    events6 = []
    rooms = min_rooms_required(events6)
    print(f"Events: {events6}")
    print(f"Min rooms: {rooms} (expected: 0)")
    assert rooms == 0, "Empty list should need 0 rooms"
    print("[PASS] Test 6 PASSED")

    # Test 7: Single event
    print("\n[Test 7] Single event")
    events7 = [(1, 2)]
    rooms = min_rooms_required(events7)
    print(f"Events: {events7}")
    print(f"Min rooms: {rooms} (expected: 1)")
    assert rooms == 1, "Single event should need 1 room"
    print("[PASS] Test 7 PASSED")

    print("\n[SUCCESS] ALL EVENT SCHEDULER TESTS PASSED!")


def test_room_assignment():
    """Test room assignment"""
    print("\n" + "=" * 70)
    print("ROOM ASSIGNMENT TEST CASES")
    print("=" * 70)

    print("\n[Test 1] Simple assignment")
    events1 = [(1, 3), (2, 4), (2, 5), (3, 6)]
    rooms = assign_room_numbers(events1)
    print(f"Events: {events1}")
    print("Room Assignments:")
    for idx in range(len(events1)):
        print(f"  Event {idx} {str(events1[idx]):20} -> {rooms[idx]}")
    print("[PASS] Test 1 PASSED")

    print("\n[Test 2] Room reuse")
    events2 = [(1, 3), (4, 6), (7, 9)]  # No overlaps - should reuse Room A
    rooms = assign_room_numbers(events2)
    print(f"Events: {events2}")
    print("Room Assignments (should reuse Room A):")
    for idx in range(len(events2)):
        print(f"  Event {idx} {str(events2[idx]):20} -> {rooms[idx]}")
    # All should be Room A since they don't overlap
    assert rooms[0] == rooms[1] == rooms[2], "Should reuse same room"
    print("[PASS] Test 2 PASSED")

    print("\n" + "=" * 70)


def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("DATA STRUCTURES & SYSTEMS DESIGN ASSIGNMENT")
    print("Complete Solution with All Test Cases")
    print("=" * 70)

    test_lru_cache()
    test_event_scheduler()
    test_room_assignment()

    print("\n" + "=" * 70)
    print("[SUCCESS] ALL TESTS PASSED - ASSIGNMENT COMPLETE! [SUCCESS]")
    print("=" * 70)
    print("\nKey Learnings:")
    print("1. LRU Cache: HashMap + Doubly Linked List = O(1) everything")
    print("2. Event Scheduler: Sweep Line Algorithm = O(n log n) efficiency")
    print("3. Room Assignment: Greedy with heap = optimal room reuse")


if __name__ == "__main__":
    main()
