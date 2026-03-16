def maxscore(inp_str):
    str_arr = inp_str.split("")
    score = 0
    iffound(str_arr)
    return score

def ifFound(inp_str):
    for i in range(len(inp_str)):
        if inp_str[i] == inp_str[i+1]:




test_cases = int(input())
while test_cases > 0 and test_cases <= test_cases:
    inp_str = input().lower()
    print(maxscore(inp_str))
    test_cases -= 1