# Babashka Curriculum: Piecewise Random Walking

A progressive curriculum for implementing self-avoiding random walks and piecewise random walks using Babashka (Clojure scripting environment).

## Learning Objectives

By completing this curriculum, you will:
- Understand random walk theory and self-avoiding walks
- Implement various random walk algorithms in Clojure/Babashka
- Build visualization tools for walk analysis
- Explore applications in polymer modeling and spatial navigation
- Practice functional programming patterns for simulation

## Prerequisites

- Basic Clojure syntax knowledge
- Babashka installed (`bb --version`)
- Understanding of basic probability concepts

## Module 1: Simple Random Walks

### 1.1 Basic 1D Random Walk

```clojure
#!/usr/bin/env bb

(defn random-step []
  (if (< (rand) 0.5) -1 1))

(defn simple-walk [n]
  (reductions + 0 (repeatedly n random-step)))

(defn walk-stats [walk]
  {:final-position (last walk)
   :max-displacement (apply max (map abs walk))
   :path walk})

;; Example usage
(-> (simple-walk 100)
    walk-stats
    (println))
```

**Exercise 1.1**: Implement a 2D random walk that moves in cardinal directions.

### 1.2 Multiple Walks and Statistics

```clojure
(defn run-multiple-walks [n-walks walk-length]
  (->> (repeatedly n-walks #(simple-walk walk-length))
       (map walk-stats)
       (map :final-position)))

(defn mean-square-displacement [positions]
  (let [squares (map #(* % %) positions)]
    (/ (reduce + squares) (count squares))))

;; Verify √n scaling
(doseq [n [10 100 1000]]
  (let [positions (run-multiple-walks 1000 n)
        msd (mean-square-displacement positions)]
    (println (format "N=%d, MSD=%.2f, √N=%.2f, MSD/N=%.4f"
                     n msd (Math/sqrt n) (/ msd n)))))
```

**Exercise 1.2**: Plot the relationship between walk length and mean square displacement.

## Module 2: Self-Avoiding Walks (SAW)

### 2.1 Basic Self-Avoiding Walk

```clojure
(defn neighbors-2d [[x y]]
  [[(inc x) y] [(dec x) y] [x (inc y)] [x (dec y)]])

(defn valid-moves [visited current]
  (->> (neighbors-2d current)
       (remove visited)))

(defn grow-saw
  ([max-steps] (grow-saw max-steps #{[0 0]} [0 0] [[0 0]]))
  ([max-steps visited current path]
   (if (>= (count path) max-steps)
     path
     (let [moves (valid-moves visited current)]
       (if (empty? moves)
         path  ; Trapped - return current path
         (let [next-pos (rand-nth moves)]
           (recur max-steps
                  (conj visited next-pos)
                  next-pos
                  (conj path next-pos))))))))

(defn saw-statistics [n-trials max-steps]
  (let [walks (repeatedly n-trials #(grow-saw max-steps))
        lengths (map count walks)
        successful (filter #(= % max-steps) lengths)]
    {:mean-length (/ (reduce + lengths) (count lengths))
     :success-rate (/ (count successful) n-trials)
     :max-achieved (apply max lengths)}))

;; Example usage
(println (saw-statistics 1000 50))
```

**Exercise 2.1**: Implement a backtracking SAW algorithm that explores all possible continuations.

### 2.2 Pivoting Algorithm for Fixed-Length SAWs

```clojure
(defn pivot-point [walk]
  (when (> (count walk) 2)
    (rand-nth (rest (butlast walk)))))

(defn rotate-around-pivot [pivot-pos walk rotation]
  (let [pivot-idx (.indexOf walk pivot-pos)
        [before after] (split-at (inc pivot-idx) walk)
        centered-after (map #(map - % pivot-pos) after)
        rotated-after (map #(apply-rotation % rotation) centered-after)
        translated-after (map #(map + % pivot-pos) rotated-after)]
    (concat before translated-after)))

(defn apply-rotation [[x y] rotation]
  (case rotation
    :90  [(- y) x]
    :180 [(- x) (- y)]
    :270 [y (- x)]
    [x y]))

(defn pivot-move [walk]
  (if-let [pivot (pivot-point walk)]
    (let [rotation (rand-nth [:90 :180 :270])
          new-walk (rotate-around-pivot pivot walk rotation)]
      (if (self-avoiding? new-walk)
        new-walk
        walk))
    walk))

(defn self-avoiding? [walk]
  (= (count walk) (count (set walk))))
```

**Exercise 2.2**: Implement the complete pivot algorithm with acceptance/rejection.

## Module 3: Piecewise Random Walks

### 3.1 Piecewise Linear Walks

A piecewise random walk consists of segments with different behavioral rules.

```clojure
(defn segment-behavior [step segment-length]
  (let [segment-num (quot step segment-length)]
    (case (mod segment-num 3)
      0 :random      ; Random direction
      1 :persistent  ; Tend to continue in same direction
      2 :avoiding))) ; Self-avoiding within segment

(defn piecewise-step [state step-num segment-length]
  (let [behavior (segment-behavior step-num segment-length)
        {:keys [position direction visited]} state]
    (case behavior
      :random 
      (random-direction-step state)
      
      :persistent 
      (persistent-direction-step state)
      
      :avoiding 
      (avoiding-step state))))

(defn random-direction-step [{:keys [position] :as state}]
  (let [new-direction (rand-nth [[1 0] [-1 0] [0 1] [0 -1]])
        new-position (map + position new-direction)]
    (-> state
        (assoc :position new-position)
        (assoc :direction new-direction)
        (update :visited conj new-position)
        (update :path conj new-position))))

(defn persistent-direction-step [{:keys [position direction] :as state}]
  (let [new-direction (if (< (rand) 0.8) direction (rand-nth [[1 0] [-1 0] [0 1] [0 -1]]))
        new-position (map + position new-direction)]
    (-> state
        (assoc :position new-position)
        (assoc :direction new-direction)
        (update :visited conj new-position)
        (update :path conj new-position))))

(defn piecewise-walk [n-steps segment-length]
  (let [initial-state {:position [0 0]
                       :direction [1 0]
                       :visited #{[0 0]}
                       :path [[0 0]]}]
    (loop [state initial-state
           step 0]
      (if (>= step n-steps)
        (:path state)
        (recur (piecewise-step state step segment-length)
               (inc step))))))
```

**Exercise 3.1**: Implement different segment behaviors (attraction, repulsion, memory).

### 3.2 Adaptive Piecewise Walks

```clojure
(defn analyze-local-density [position visited radius]
  (let [nearby (filter #(<= (euclidean-distance position %) radius) visited)]
    (count nearby)))

(defn adaptive-behavior [position visited path-length]
  (let [density (analyze-local-density position visited 3)
        recent-displacement (recent-displacement-trend path-length)]
    (cond
      (> density 8) :escape     ; High density - try to escape
      (< recent-displacement 2) :explore  ; Low movement - explore more
      :else :normal)))

(defn adaptive-piecewise-walk [n-steps]
  (loop [position [0 0]
         visited #{[0 0]}
         path [[0 0]]
         step 0]
    (if (>= step n-steps)
      path
      (let [behavior (adaptive-behavior position visited (count path))
            next-pos (choose-next-position position visited behavior)]
        (recur next-pos
               (conj visited next-pos)
               (conj path next-pos)
               (inc step))))))
```

**Exercise 3.2**: Implement a walk that adapts based on local topology.

## Module 4: Analysis and Visualization

### 4.1 Walk Metrics

```clojure
(defn end-to-end-distance [walk]
  (euclidean-distance (first walk) (last walk)))

(defn radius-of-gyration [walk]
  (let [center-of-mass (center-of-mass walk)
        squared-distances (map #(squared-distance % center-of-mass) walk)]
    (Math/sqrt (/ (reduce + squared-distances) (count walk)))))

(defn fractal-dimension [walk]
  (let [n (count walk)
        r-ee (end-to-end-distance walk)]
    (if (> r-ee 0)
      (/ (Math/log r-ee) (Math/log n))
      0)))

(defn walk-analysis [walk]
  {:length (count walk)
   :end-to-end-distance (end-to-end-distance walk)
   :radius-of-gyration (radius-of-gyration walk)
   :fractal-dimension (fractal-dimension walk)
   :visited-sites (count (set walk))})
```

### 4.2 ASCII Visualization

```clojure
(defn visualize-walk [walk]
  (let [xs (map first walk)
        ys (map second walk)
        min-x (apply min xs)
        max-x (apply max xs)
        min-y (apply min ys)
        max-y (apply max ys)
        width (- max-x min-x)
        height (- max-y min-y)
        grid (into {} (map-indexed 
                       (fn [i pos] [pos (char (+ (int \a) (mod i 26)))]) 
                       walk))]
    (doseq [y (range max-y (dec min-y) -1)]
      (doseq [x (range min-x (inc max-x))]
        (print (get grid [x y] "·")))
      (println))))

;; Example usage
(-> (grow-saw 20)
    visualize-walk)
```

**Exercise 4.1**: Create a SVG export function for walks.

## Module 5: Advanced Topics

### 5.1 Monte Carlo Methods

```clojure
(defn metropolis-step [walk temperature]
  (let [proposed-walk (pivot-move walk)
        energy-diff (energy-difference walk proposed-walk)
        accept? (or (<= energy-diff 0)
                   (< (rand) (Math/exp (/ (- energy-diff) temperature))))]
    (if accept? proposed-walk walk)))

(defn monte-carlo-saw [initial-walk n-steps temperature]
  (reduce (fn [walk _] (metropolis-step walk temperature))
          initial-walk
          (range n-steps)))
```

### 5.2 Polymer Collapse Modeling

```clojure
(defn contact-energy [walk]
  (->> walk
       (map-indexed vector)
       (mapcat (fn [[i pos]]
                 (map (fn [[j other-pos]]
                        (when (and (> (- j i) 1)
                                   (= 1 (manhattan-distance pos other-pos)))
                          -1))
                      (map-indexed vector walk))))
       (remove nil?)
       (reduce +)))

(defn temperature-series [walk temps n-steps-per-temp]
  (reduce (fn [current-walk temp]
            (let [final-walk (monte-carlo-saw current-walk n-steps-per-temp temp)]
              (println (format "T=%.2f, Energy=%.1f, Rg=%.2f"
                              temp
                              (contact-energy final-walk)
                              (radius-of-gyration final-walk)))
              final-walk))
          walk
          temps))
```

## Projects and Applications

### Project 1: Protein Folding Simulation
Implement a simplified protein folding model using self-avoiding walks with hydrophobic/hydrophilic interactions.

### Project 2: Urban Navigation
Model pedestrian movement in a city grid with obstacles and attractions.

### Project 3: Polymer Phase Transitions
Study the coil-globule transition in polymer chains.

### Project 4: Diffusion-Limited Aggregation
Implement DLA using biased random walks.

## Further Reading

- Sokal, A. "Monte Carlo methods for the self-avoiding walk"
- Madras, N. & Slade, G. "The Self-Avoiding Walk"
- de Gennes, P.G. "Scaling Concepts in Polymer Physics"
- Flory, P.J. "Principles of Polymer Chemistry"

## Assessment

Complete all exercises and one final project. Submit code with documentation and analysis of results.

---

*This curriculum provides a foundation for understanding random walks through practical implementation in Babashka. Each module builds upon previous concepts while introducing new mathematical and computational techniques.*