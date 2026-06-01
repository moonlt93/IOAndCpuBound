package com.demo.webfluxside.controller

import com.demo.webfluxside.domain.event.StreamEvent
import com.demo.webfluxside.usecase.DBUseCase
import kotlinx.coroutines.flow.Flow
import org.springframework.http.MediaType
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController

@RestController
class DBIOController(
    private val dbUseCase: DBUseCase
) {

    @GetMapping("/benchmark/sync")
    fun sync(
        @RequestParam startMonth: Int,
        @RequestParam endMonth: Int
    ): Map<String, Any> {
        val start = System.currentTimeMillis()

        val result = dbUseCase.syncCalculateIO(startMonth, endMonth)

        return mapOf(
            "mode" to "sync",
            "result" to result,
            "elapsedMs" to (System.currentTimeMillis() - start)
        )
    }

    @GetMapping("/benchmark/async")
    suspend fun async(
        @RequestParam startMonth: Int,
        @RequestParam endMonth: Int
    ): Map<String, Any> {
        val start = System.currentTimeMillis()

        val result = dbUseCase.asyncCalculateIO(startMonth, endMonth)

        return mapOf(
            "mode" to "async",
            "result" to result,
            "elapsedMs" to (System.currentTimeMillis() - start)
        )
    }

    @GetMapping(
        "/benchmark/stream",
        produces = [MediaType.TEXT_EVENT_STREAM_VALUE]
    )
    fun stream(
        @RequestParam startMonth: Int,
        @RequestParam endMonth: Int
    ): Flow<StreamEvent> {
        return dbUseCase.streamCalculateIO(startMonth, endMonth)
    }
}