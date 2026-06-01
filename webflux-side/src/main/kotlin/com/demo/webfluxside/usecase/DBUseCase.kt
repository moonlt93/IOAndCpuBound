package com.demo.webfluxside.usecase

import com.demo.webfluxside.domain.event.StreamEvent
import kotlinx.coroutines.flow.Flow

interface DBUseCase {

    fun syncCalculateIO(startMonth: Int, endMonth: Int): Int

    fun streamCalculateIO(startMonth: Int, endMonth: Int): Flow<StreamEvent>

    suspend fun asyncCalculateIO(startMonth: Int, endMonth: Int): Int
}