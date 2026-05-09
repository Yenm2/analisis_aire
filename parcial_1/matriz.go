package main

import (
	"fmt"
	"math/rand"
	"sync"
	"time"
)

const filas = 1000
const cols = 1000

func main() {
	matriz := make([][]int, filas)
	for i := range matriz {
		matriz[i] = make([]int, cols)
	}

	// --- MODO SECUENCIAL ---
	start := time.Now()
	r := rand.New(rand.NewSource(time.Now().UnixNano()))
	for i := 0; i < filas; i++ {
		for j := 0; j < cols; j++ {
			matriz[i][j] = r.Intn(100)
		}
	}
	fmt.Printf("Tiempo Secuencial: %v\n", time.Since(start))

	// --- MODO CONCURRENTE ---
	var wg sync.WaitGroup
	start = time.Now()
	for i := 0; i < filas; i++ {
		wg.Add(1)
		go func(f int) {
			defer wg.Done()
			localRand := rand.New(rand.NewSource(time.Now().UnixNano() + int64(f)))
			for j := 0; j < cols; j++ {
				matriz[f][j] = localRand.Intn(100)
			}
		}(i)
	}
	wg.Wait()
	fmt.Printf("Tiempo Concurrente: %v\n", time.Since(start))
}
