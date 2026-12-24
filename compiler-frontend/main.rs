// fn cprintf(fmt: StaticCStr, item: UInt32) {
//     // Code injected here
// }
// fn panic(msg: StaticCStr) {
    // Code injected here
// }

// fn divCeil_method(me: UInt, rh: UInt) UInt {
    // quotient: = me / rh;
    // leftover: = me - (quotient * rh);
    // if leftover > 0 {
    //     ret quotient + 1;
    // } else {
    //     ret quotient;
    // }
    // me / other 
    // ...
// }

// fn method_UInt_divCeil() {
    // ret me 
// }

// identity fn(T|) T {

// }

// processNumbers fn(foodGood: Bool, modifier: UInt32) UInt32 {
//     driveGood: Bool = true
//     lifeGood: = foodGood and driveGood

//     1000

//     val: UInt32 = 1
//     val = 10

//     doIf: = lifeGood
//     if doIf {
//         val = 40
//     } else {
//         val = 30
//     }
//     val = val / 10

//     val2: UInt32 = 4000 + 100
//     val2 = val2 - 1000
//     val3: = val + val2
//     val3 = val3 * 10
//     cprintf(c"Pre Result: %d\n", val3)
//     val3 = val3 * modifier

//     ret val3
// }

// fn complex_ret(arg: Bool) UInt32 {
    // if arg {
    //     ret 10
    // } else {
    //     ret 20
    // }
// }

// alignment: 4 bytes
// size: 12 bytes
struct Triple{
    a: UInt32
    b: UInt32
    c: Bool
}

// test_struct fn() {
//     triple: = Triple{
//         b .= 999
//         c .= true
//         a .= 20
//     }

//     cprintf(c"a: %d\n", triple.a)
//     cprintf(c"b: %d\n", triple.b)

//     if triple.c {
//         cprintf(c"c: true", 0)
//     } else {
//         cprintf(c"c: false", 0)
//     }
// }

// ERROR_STR const: StaticCStr = c"Could not convert!"

// fn odd() UInt {
//     ({
//         ret 3
//         cprintf(c"woof", 0)
//     })

//     cprintf(c"woof", 0)
// }

// fn would_panic(item: Void, a: Never) Never {
//     // ret 3
//     panic(c"Would Panic!\n")
// }

fn main() {
    // a: Never = {
        // panic(c"paniccc\n");
    // }
    // {
        // a: = 3
    // }

    // break 10
    // TODO test breaks outside of loops

    // a: = 1
    // {
    //     b: = 3
    //     {
    //         c: = 4
    //         cprintf(c"meowww %d\n", b)
    //     }
    // }
    // cprintf(c"cmeowww %d\n", a)

    i: = 0
    mable: = while i < 20 {
        i = i + 1
        if i % 2 == 0 {
            skip
        }
        cprintf(c"loop: %d\n", i)
        // skip
    }

    // birch: = loop {
    //     if true {
    //         break 20
    //     }

    //     ^10
    // }

    g: UInt32 = 95 + 1
    // panic(c"meow\n")
    cprintf(c"meowww\n", 0)
    // a = 3
    // a: = Void
    // odd(3, a, 98)
    // cprintf(c"meow\n", 0)
    // would_panic()
    // if false or false {
    //     cprintf(c"meow\n", 0)
    // } else {
    //     cprintf(c"mrrp\n", 0)
    // }
    // cprintf(c"meow\n", 0)
    // cprintf(c"mrrp\n", 0)
    // cprintf(c"meowwwwwwwwwwwwwwwww\n", 0)
    // cprintf(c"meow             wwww\n", 0)
    // cprintf(c"meow ww \n", 0)
    // cprintf(c"me                          ow\n", 0)
    // cprintf(c"meowwwwwwwwwwwwwwwwwwwww\n", 0)
    // cprintf(c"meow\n", 0)
    // cprintf(c"meow\n", 0)
    // george: = Void
    // panic(c"Panic!\n")

    // george: = (if false {
    //     ^6
    // } else {
    //     ^3
    // })

    // cprintf(c"meow: %d\n", george)
    
    // val: = ({
    //     cprintf(c"meow\n", 0)
    //     ^3
    // })

    // cprintf(c"meow: %d\n", val)

    // {
        // cprintf(c"meow", 0)
    // }
    // item: UInt32 = complex_ret(true)

    // lh: UInt = 7
    // item: = lh.divCeil(2)
    // a: UInt = 2
    // c: = item + a

    // cprintf(c"item: %d", item)


    // result: = processNumbers(false, 2)

    // cprintf(c"Hello World\n", 0)

    // a: = 1
    // b: = 2
    // c: = a + b

    // panic(c"Panic!\n")
    // cprintf(c"This should not print\n", 0)

    // u32: UInt32 = 100
    // u64: = as(UInt, u32)
    
    // i64: Int = 200
    // i32: Int32 = as(Int, u64)

}