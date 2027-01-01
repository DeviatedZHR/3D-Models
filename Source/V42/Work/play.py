from bundle import *
names=['ExpressionController','InteractionController','PerformanceManager','SecondaryMotion','CharacterAPI']
if __name__=='__main__':
 qa('movie',(p/'movie.js').read_text(),[],names)
