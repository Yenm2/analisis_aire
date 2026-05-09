package parcial_1;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.TimeUnit;

public class LlenadoMatriz {
    private static final int FILAS = 1000;
    private static final int COLS = 1000;
    private static int[][] matriz = new int[FILAS][COLS];

    public static void main(String[] args) throws InterruptedException {
        // --- MODO SECUENCIAL ---
        long inicioSec = System.currentTimeMillis();
        for (int i = 0; i < FILAS; i++) {
            for (int j = 0; j < COLS; j++) {
                matriz[i][j] = ThreadLocalRandom.current().nextInt(1, 101);
            }
        }
        long finSec = System.currentTimeMillis();
        System.out.println("Tiempo Secuencial: " + (finSec - inicioSec) + "ms");

        // --- MODO CONCURRENTE (THREADS) ---
        long inicioConc = System.currentTimeMillis();
        // Creamos un pool de hilos basado en los núcleos disponibles
        int nucleos = Runtime.getRuntime().availableProcessors();
        ExecutorService executor = Executors.newFixedThreadPool(nucleos);

        for (int i = 0; i < FILAS; i++) {
            final int filaActual = i;
            executor.execute(() -> {
                for (int j = 0; j < COLS; j++) {
                    // Cada hilo llena una fila completa
                    matriz[filaActual][j] = ThreadLocalRandom.current().nextInt(1, 101);
                }
            });
        }

        executor.shutdown();
        executor.awaitTermination(1, TimeUnit.MINUTES);
        long finConc = System.currentTimeMillis();
        System.out.println("Tiempo Concurrente (" + nucleos + " hilos): " + (finConc - inicioConc) + "ms");
    }
}
