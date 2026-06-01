package com.demo.webfluxside.component

import org.springframework.stereotype.Component

@Component
class Calculator {

    private fun isPrime(n: Int): Boolean {

        if (n < 2) return false

        if (n == 2) return true

        if (n % 2 == 0) return false

        var i = 3

        while (i * i <= n) {

            if (n % i == 0) return false

            i += 2

        }

        return true

    }

    public fun countPrimes(start: Int, end: Int): Int {

        var count = 0

        for (n in start..end) {

            if (isPrime(n)) count++

        }

        return count

    }
}