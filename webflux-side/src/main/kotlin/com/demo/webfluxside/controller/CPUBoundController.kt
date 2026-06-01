package com.demo.webfluxside.controller

import com.demo.webfluxside.component.Calculator
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController

@RestController
class CPUBoundController(
    private val calculator: Calculator
) {

    @GetMapping("/cpu/single")
    fun cpuSingle(

        @RequestParam(defaultValue = "3000000") n: Int

    ): Map<String, Any> {

        val started = System.currentTimeMillis()

        val count = calculator.countPrimes(1, n)

        return mapOf(

            "mode" to "single",
            "n" to n,
            "count" to count,
            "elapsedMs" to (System.currentTimeMillis() - started)

        )

    }

    @GetMapping("/cpu/coroutine")
    suspend fun cpuCoroutine(
        @RequestParam(defaultValue = "3000000") n: Int,
        @RequestParam(defaultValue = "8") chunks: Int
    ): Map<String, Any> = coroutineScope {
        val started = System.currentTimeMillis()
        val chunkSize = n / chunks

        val jobs = (0 until chunks).map { index ->
            async(Dispatchers.Default) {
                val start = index * chunkSize + 1
                val end = if (index == chunks - 1) n else (index + 1) * chunkSize
                calculator.countPrimes(start, end)
            }
        }

        val count = jobs.awaitAll().sum()

        mapOf(
            "mode" to "coroutine",
            "n" to n,
            "chunks" to chunks,
            "count" to count,
            "elapsedMs" to (System.currentTimeMillis() - started)
        )
    }

    private val limitedCpuDispatcher =
        Dispatchers.Default.limitedParallelism(
            Runtime.getRuntime().availableProcessors()
        )

    @GetMapping("/cpu/limited")
    suspend fun cpuLimited(
        @RequestParam(defaultValue = "3000000") n: Int,
        @RequestParam(defaultValue = "16") chunks: Int
    ): Map<String, Any> = coroutineScope {
        val started = System.currentTimeMillis()
        val chunkSize = n / chunks

        val jobs = (0 until chunks).map { index ->
            async(limitedCpuDispatcher) {
                val start = index * chunkSize + 1
                val end = if (index == chunks - 1) n else (index + 1) * chunkSize
                calculator.countPrimes(start, end)
            }
        }

        val count = jobs.awaitAll().sum()

        mapOf(
            "mode" to "limited",
            "n" to n,
            "chunks" to chunks,
            "count" to count,
            "elapsedMs" to (System.currentTimeMillis() - started)
        )
    }
}